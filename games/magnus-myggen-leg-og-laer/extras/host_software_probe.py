#!/usr/bin/env python3
"""One owned MM1 host-window probe; never changes host display settings.
Test-only python-xlib/Pillow required. Screenshots/events target only the new
presenter window; no root screenshot or unrelated input injection.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import time
from Xlib import X, display
from test_software_view_x11 import screenshot, maximize

IMAGE_SHA='30687aa0810860aac9f4b7be5b61a64d4fc4d10d37861b14e1bb2adea57ea537'
TITLE='Magnus & Myggen - skalerbart vindue'

def windows(d):
    p=d.screen().root.get_full_property(d.intern_atom('_NET_CLIENT_LIST'),X.AnyPropertyType)
    return [d.create_resource_object('window',n) for n in p.value] if p else []

def main():
    parser=argparse.ArgumentParser();parser.add_argument('image',type=Path);parser.add_argument('root',type=Path)
    parser.add_argument('--seconds',type=int,default=120);parser.add_argument('--maximize-at',type=float)
    parser.add_argument('--expected-sha256',default=IMAGE_SHA,help='Explicit exact artifact hash; default retained original')
    parser.add_argument('--appdir-probe',action='store_true',help='Explicit unbundled diagnostic candidate; not AppImage acceptance')
    args=parser.parse_args();root=args.root.resolve()
    if root.exists():raise SystemExit('Refusing to reuse an existing probe root')
    if args.appdir_probe:
        if not args.image.is_dir() or not (args.image/'SOFTWARE-SCALING.enabled').is_file():raise SystemExit('Not a software-scaling AppDir')
        entry=args.image/'AppRun';artifact_hash=None
    else:
        with args.image.open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=args.expected_sha256:raise SystemExit('Wrong artifact hash')
        entry=args.image;artifact_hash=args.expected_sha256
    d=display.Display()
    if any(w.get_wm_name()==TITLE for w in windows(d)):raise SystemExit('Existing presenter found; refusing another window')
    root.mkdir(parents=True);(root/'state').mkdir()
    env=dict(os.environ,MM1_APPIMAGE_STATE_DIR=str(root/'state'))
    selected={k:v for k,v in env.items() if k in ('DISPLAY','XDG_SESSION_TYPE','XDG_CURRENT_DESKTOP','LANG','LANGUAGE','LC_ALL') or k.startswith('LC_')}
    selected['x11_screen']={'width':d.screen().width_in_pixels,'height':d.screen().height_in_pixels,'width_mm':d.screen().width_in_mms,'height_mm':d.screen().height_in_mms,'depth':d.screen().root_depth}
    (root/'environment.json').write_text(json.dumps(selected,indent=2)+'\n')
    proc=None;view=None;maxed=False;start=time.monotonic();last_shot=-20;events=[];forced=False
    try:
        with open(root/'game.log','w') as log:
            proc=subprocess.Popen([str(entry.resolve())],env=env,stdout=log,stderr=log,start_new_session=True)
            (root/'pid').write_text(str(proc.pid)+'\n')
            while proc.poll() is None and time.monotonic()-start<args.seconds:
                elapsed=time.monotonic()-start
                if view is None:
                    matches=[w for w in windows(d) if w.get_wm_name()==TITLE]
                    if len(matches)==1:
                        view=matches[0]
                        view.change_attributes(event_mask=X.StructureNotifyMask|X.FocusChangeMask|X.PointerMotionMask|X.ButtonReleaseMask|X.KeyReleaseMask);d.sync()
                        (root/'window.json').write_text(json.dumps({'id':view.id,'display':env.get('DISPLAY'),'pid':proc.pid})+'\n')
                if view is not None:
                    while d.pending_events():
                        e=d.next_event();row={'t':round(elapsed,3),'type':e.type}
                        for k in ('x','y','width','height','event_x','event_y','detail','state'):
                            if hasattr(e,k):row[k]=getattr(e,k)
                        events.append(row)
                    if args.maximize_at is not None and not maxed and elapsed>=args.maximize_at:
                        events.append({'t':round(elapsed,3),'action':'owned-window EWMH maximize'})
                        maximize(d,view,True);maxed=True
                    if elapsed-last_shot>=20:
                        try:screenshot(d,view,root/f'frame-{int(elapsed):03d}.png')
                        except Exception as exc:events.append({'t':elapsed,'capture_error':str(exc)})
                        last_shot=elapsed
                time.sleep(.1)
            if proc.poll() is None:
                forced=True;os.killpg(proc.pid,signal.SIGTERM)
                try:proc.wait(timeout=20)
                except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGKILL);proc.wait(timeout=5)
    finally:
        if proc is not None and proc.poll() is None:
            os.killpg(proc.pid,signal.SIGTERM)
            try:proc.wait(timeout=20)
            except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGKILL);proc.wait(timeout=5)
        d.close()
        (root/'events.json').write_text(json.dumps(events,indent=2)+'\n')
        text=(root/'game.log').read_text(errors='replace') if (root/'game.log').exists() else ''
        crashed='Unhandled page fault' in text or 'Unhandled exception' in text
        result={'artifact_sha256':artifact_hash,'appdir_probe':args.appdir_probe,'entry':str(entry.resolve()),'raw_exit':proc.returncode if proc else None,'forced_cleanup':forced,'crash_detected':crashed,'elapsed':round(time.monotonic()-start,3),'maximized_by_harness':maxed,'normal_exit_verified':False}
        (root/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
    return 1 if crashed else (143 if forced else 0)

if __name__=='__main__':raise SystemExit(main())

#!/usr/bin/env python3
"""Private-X11 manual acceptance driver; never connects to the user's display.
Requires test-only python-xlib/Pillow and explicit Xvfb/Openbox paths.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from Xlib import X, XK
from Xlib.ext import xtest
from test_software_view_x11 import start_x, connect, screenshot, maximize, click

HERE=Path(__file__).resolve().parent

def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['start','capture','click','max','restore','key']);p.add_argument('runtime',type=Path);p.add_argument('args',nargs='*');a=p.parse_args()
    r=a.runtime.resolve()
    if a.action=='start':
        r.mkdir(parents=True,exist_ok=True)
        (r/'outer').mkdir(exist_ok=True)
        xvfb=os.environ['MM1_TEST_XVFB']
        server,env=start_x(r/'outer','1280x900x24',xvfb)
        wmroot=Path(os.environ['MM1_TEST_WM']).parent.parent
        wm=None;child=None
        try:
            with open(r/'wm.log','w') as log:
                wm=subprocess.Popen([os.environ['MM1_TEST_WM'],'--sm-disable'],env=dict(env,LD_LIBRARY_PATH=os.environ['MM1_TEST_WM_LIB'],XDG_DATA_DIRS=str(wmroot/'share')+':/usr/share'),stdout=log,stderr=log)
            (r/'display.json').write_text(json.dumps({k:env[k] for k in ('DISPLAY','XAUTHORITY')}))
            env.update(MM1_APPIMAGE_STATE_DIR=str(r/'state'),MM1_RUNTIME_DIR=str(r/'state'),WINEPREFIX=str(r/'state/wineprefix32'))
            # Cleanup uses a caller-selected exact matching server and fresh prefix.
            if os.environ.get('MM1_TEST_WINESERVER'):env['WINESERVER']=os.environ['MM1_TEST_WINESERVER']
            command=[sys.executable,str(HERE/'software_display.py'),'--xvfb',xvfb,'--viewer',os.environ['MM1_TEST_VIEWER'],'--',a.args[0]]
            if os.environ.get('MM1_TEST_ALREADY_WRAPPED')=='1':command=[a.args[0]]
            with open(r/'game.log','w') as log:
                child=subprocess.Popen(command,env=env,stdout=log,stderr=log)
                result=child.wait()
            (r/'exit.json').write_text(json.dumps({'exit_code':result}));return result
        finally:
            for proc in (child,wm,server):
                if proc is not None and proc.poll() is None:
                    proc.terminate()
                    try:proc.wait(timeout=10)
                    except subprocess.TimeoutExpired:proc.kill();proc.wait()
    env=json.loads((r/'display.json').read_text());d=connect(env)
    try:
        prop=d.screen().root.get_full_property(d.intern_atom('_NET_CLIENT_LIST'),X.AnyPropertyType)
        windows=[d.create_resource_object('window',w) for w in prop.value] if prop else []
        w=next((w for w in windows if w.get_wm_name()=='Magnus & Myggen - skalerbart vindue'),None)
        if w is None:raise RuntimeError('No presenter window')
        if a.action=='max':maximize(d,w,True)
        elif a.action=='restore':maximize(d,w,False)
        elif a.action=='click':click(d,w,int(a.args[0]),int(a.args[1]))
        elif a.action=='key':
            w.set_input_focus(X.RevertToParent,X.CurrentTime);d.sync()
            for k in a.args:
                code=d.keysym_to_keycode(XK.string_to_keysym(k));xtest.fake_input(d,X.KeyPress,code);d.sync();time.sleep(.08);xtest.fake_input(d,X.KeyRelease,code);d.sync();time.sleep(.08)
        time.sleep(.2)
        name=a.args[0] if a.action=='capture' and a.args else a.action
        image=r/(name+'.png');screenshot(d,w,image)
        g=w.get_geometry();print(json.dumps({'image':str(image),'client_size':[g.width,g.height]}))
    finally:d.close()

if __name__=='__main__':raise SystemExit(main())

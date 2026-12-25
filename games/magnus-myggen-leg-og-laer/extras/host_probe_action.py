#!/usr/bin/env python3
"""Target only a still-live, recorded MM1 test presenter. Diagnostic utility."""
import argparse
import json
import os
from pathlib import Path
import time
from Xlib import X, XK, display, protocol
from test_software_view_x11 import screenshot, maximize
from host_software_probe import TITLE

p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('action',choices=['capture','click','key','restore','max']);p.add_argument('values',nargs='*');a=p.parse_args()
meta=json.loads((a.root/'window.json').read_text());os.kill(meta['pid'],0)
d=display.Display(meta['display']);w=d.create_resource_object('window',meta['id'])
if w.get_wm_name()!=TITLE:raise SystemExit('Recorded window identity changed')
g=w.get_geometry();row={'action':a.action,'values':a.values,'size':[g.width,g.height],'wall_time':time.time()}
if a.action in ('max','restore'):maximize(d,w,a.action=='max')
elif a.action=='click':
    nx,ny=map(int,a.values);assert 0<=nx<640 and 0<=ny<480
    vw=min(g.width,g.height*640//480);vh=min(g.height,g.width*480//640)
    x=(g.width-vw)//2+nx*vw//640;y=(g.height-vh)//2+ny*vh//480
    row['outer_point']=[x,y]
    common=dict(time=X.CurrentTime,root=d.screen().root,window=w,child=X.NONE,root_x=0,root_y=0,event_x=x,event_y=y,same_screen=1)
    w.send_event(protocol.event.MotionNotify(detail=X.NotifyNormal,state=0,**common),event_mask=X.PointerMotionMask)
    d.sync();time.sleep(.12)
    w.send_event(protocol.event.ButtonPress(detail=1,state=0,**common),event_mask=X.ButtonPressMask)
    d.sync();time.sleep(.12)
    w.send_event(protocol.event.ButtonRelease(detail=1,state=X.Button1Mask,**common),event_mask=X.ButtonReleaseMask)
elif a.action=='key':
    code=d.keysym_to_keycode(XK.string_to_keysym(a.values[0]));assert code
    common=dict(time=X.CurrentTime,root=d.screen().root,window=w,child=X.NONE,root_x=0,root_y=0,event_x=0,event_y=0,same_screen=1,state=0,detail=code)
    row['press_monotonic']=time.monotonic()
    row['keycode']=code;row['key_state']=0
    w.send_event(protocol.event.KeyPress(**common),event_mask=X.KeyPressMask);d.sync();time.sleep(.12)
    row['release_monotonic']=time.monotonic()
    w.send_event(protocol.event.KeyRelease(**common),event_mask=X.KeyReleaseMask)
d.sync();time.sleep(1)
path=a.root/('action-'+str(time.time_ns())+'.png');screenshot(d,w,path);row['screenshot']=str(path)
with (a.root/'actions.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
print(json.dumps(row));d.close()

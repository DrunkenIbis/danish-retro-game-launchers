#!/usr/bin/env python3
"""Private display cursor evidence. Captures both server cursor and actual view.
Usage: runtime label [hover|click|max|restore|capture] [game_x game_y]
Never connects to host DISPLAY. Game coordinates are mapped to current viewport.
"""
import json
from pathlib import Path
import sys
import time
from PIL import Image
from Xlib import X
from Xlib.ext import xtest
from test_software_view_x11 import connect,screenshot,maximize,click
from test_software_cursor import NativeCursor

r=Path(sys.argv[1]).resolve();label=sys.argv[2];action=sys.argv[3] if len(sys.argv)>3 else 'capture'
env=json.loads((r/'display.json').read_text());d=connect(env)
prop=d.screen().root.get_full_property(d.intern_atom('_NET_CLIENT_LIST'),X.AnyPropertyType)
w=next(d.create_resource_object('window',n) for n in prop.value if d.create_resource_object('window',n).get_wm_name()=='Magnus & Myggen - skalerbart vindue')
inner=None
for proc in Path('/proc').glob('[0-9]*/cmdline'):
    try:args=[x.decode() for x in proc.read_bytes().split(b'\0') if x]
    except (OSError,UnicodeError):continue
    if len(args)>=3 and args[-3].endswith('/software-view.elf') and args[-1].startswith(str(r)+'/state/'):
        inner=dict(DISPLAY=args[-2],XAUTHORITY=args[-1]);break
assert inner,'No owned inner presenter'
# python-xlib does not accept libX11's FamilyWild cookie; derive a private
# test-client local record without changing the running server's auth file.
import os,struct
blob=Path(inner['XAUTHORITY']).read_bytes();off=2;fields=[]
for _ in range(4):
    n=struct.unpack_from('!H',blob,off)[0];off+=2;fields.append(blob[off:off+n]);off+=n
field=lambda b:struct.pack('!H',len(b))+b
auth=r/'inner-client.auth';auth.write_bytes(struct.pack('!H',256)+field(os.uname().nodename.encode())+field(inner['DISPLAY'][1:].encode())+field(fields[2])+field(fields[3]));auth.chmod(0o600)
inner['XAUTHORITY']=str(auth)
i=connect(inner);native=NativeCursor(inner);host=NativeCursor(env)
try:
    if action in ('max','restore'):maximize(d,w,action=='max')
    g=w.get_geometry();rw=min(g.width,g.height*640//480);rh=min(g.height,g.width*480//640);ox=(g.width-rw)//2;oy=(g.height-rh)//2
    if action in ('hover','click'):
        x,y=map(int,sys.argv[4:6]);px=ox+x*rw//640;py=oy+y*rh//480
        w.set_input_focus(X.RevertToParent,X.CurrentTime);d.sync()
        dest=d.screen().root.translate_coords(w,px,py)
        xtest.fake_input(d,X.MotionNotify,x=dest.x,y=dest.y);d.sync();time.sleep(.35)
        if action=='click':click(d,w,px,py)
    time.sleep(.3)
    c=native.image();h=host.image()
    im=screenshot(d,w,r/(label+'-outer.png'))
    raw=screenshot(i,i.screen().root,r/(label+'-inner-framebuffer.png'))
    cursor=Image.new('RGBA',(c['width'],c['height']))
    # Unpremultiply solely for PNG evidence; original longs retained in JSON.
    cursor.putdata([(min(255,((v>>16)&255)*255//(v>>24)),min(255,((v>>8)&255)*255//(v>>24)),min(255,(v&255)*255//(v>>24)),v>>24) if v>>24 else (0,0,0,0) for v in c['pixels']])
    cursor.save(r/(label+'-inner-cursor.png'))
    raw.paste(cursor,(c['x']-c['xhot'],c['y']-c['yhot']),cursor);raw.save(r/(label+'-inner-with-cursor.png'))
    info=dict(action=action,inner=c,host=h,viewport=[ox,oy,rw,rh],size=[g.width,g.height])
    (r/(label+'.json')).write_text(json.dumps(info,indent=2)+'\n')
    print(json.dumps({k:v for k,v in info.items() if k not in ('inner','host')}|{'inner_cursor':{k:v for k,v in c.items() if k!='pixels'},'host_visible_pixels':sum(bool(v>>24) for v in h['pixels']),'outer':str(r/(label+'-outer.png'))}))
finally:
    native.close();host.close();d.close();i.close()

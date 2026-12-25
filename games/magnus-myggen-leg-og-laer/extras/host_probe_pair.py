#!/usr/bin/env python3
"""Read-only paired inner framebuffer / owned outer window capture."""
import argparse,json,os,time
from pathlib import Path
from Xlib import display
from PIL import Image
from host_software_probe import TITLE
from test_software_view_x11 import screenshot
p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('label');a=p.parse_args();r=a.root.resolve()
assert a.label.replace('-','').isalnum()
m=json.loads((r/'window.json').read_text());os.kill(m['pid'],0)
d=display.Display(m['display']);w=d.create_resource_object('window',m['id']);assert w.get_wm_name()==TITLE
target=str(r/'state/wineprefix32');env=None
for proc in Path('/proc').iterdir():
    if not proc.name.isdigit():continue
    try:
        cmd=(proc/'cmdline').read_bytes()
        if b'winevdm.exe\0--app-name' not in cmd:continue
        e=dict(x.decode().split('=',1) for x in (proc/'environ').read_bytes().split(b'\0') if b'=' in x)
        if e.get('WINEPREFIX')==target:env=e;break
    except (PermissionError,FileNotFoundError,ProcessLookupError):pass
if env is None:raise SystemExit('No matching running game')
# python-xlib needs a local-family entry; keep the server's auth untouched.
import struct,tempfile
raw=Path(env['XAUTHORITY']).read_bytes();pos=2;fields=[]
for _ in range(4):
    n=struct.unpack('!H',raw[pos:pos+2])[0];pos+=2;fields.append(raw[pos:pos+n]);pos+=n
assert fields[2]==b'MIT-MAGIC-COOKIE-1' and len(fields[3])==16 and pos==len(raw)
def field(b):return struct.pack('!H',len(b))+b
with tempfile.NamedTemporaryFile(prefix='paired-auth-',dir=r) as auth:
    auth.write(struct.pack('!H',256)+field(os.uname().nodename.encode())+field(env['DISPLAY'].split(':')[1].split('.')[0].encode())+field(fields[2])+field(fields[3]));auth.flush()
    os.environ['XAUTHORITY']=auth.name;inner=display.Display(env['DISPLAY'])
root=inner.screen().root
inventory=[]
for win in root.query_tree().children:
    attr=win.get_attributes();geo=win.get_geometry()
    inventory.append({'id':win.id,'title':win.get_wm_name(),'depth':geo.depth,'colormap':attr.colormap.id if attr.colormap else None,'map_state':attr.map_state})
(r/('graphics-'+a.label+'.json')).write_text(json.dumps({'root_depth':root.get_geometry().depth,'installed_colormaps':[c.id for c in root.list_installed_colormaps()],'children':inventory},indent=2)+'\n')
g=root.get_geometry();assert (g.width,g.height)==(640,480)
base=r/('pair-'+a.label);times=[]
for conn,win,suffix in ((inner,root,'inner-before'),(d,w,'outer'),(inner,root,'inner-after')):
    times.append(time.monotonic());screenshot(conn,win,str(base)+'-'+suffix+'.png')
inner.close();d.close()
a1=Image.open(str(base)+'-inner-before.png').convert('RGB');a2=Image.open(str(base)+'-inner-after.png').convert('RGB');out=Image.open(str(base)+'-outer.png').convert('RGB')
ww,hh=out.size;vw=min(ww,hh*640//480);vh=min(hh,ww*480//640);vx=(ww-vw)//2;vy=(hh-vh)//2
stable=match=topstable=topmatch=0
for y in range(480):
    for x in range(640):
        c=a1.getpixel((x,y))
        if c!=a2.getpixel((x,y)):continue
        ox=vx+(x*vw+639)//640;oy=vy+(y*vh+479)//480
        ok=out.getpixel((ox,oy))==c
        stable+=1;match+=ok
        if y<180:topstable+=1;topmatch+=ok
result={'label':a.label,'capture_monotonic':times,'inner_size':[640,480],'outer_size':[ww,hh],'viewport':[vx,vy,vw,vh],'stable_native_samples':stable,'matching_outer_samples':match,'top180_stable_samples':topstable,'top180_matching_outer_samples':topmatch,'method':'One outer pixel per native pixel using exact floor-nearest inverse; exclude inner pixels changing across the bracket'}
Path(str(base)+'.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))

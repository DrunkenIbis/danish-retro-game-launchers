#!/usr/bin/python3
from pathlib import Path
import sys,os,struct,select,subprocess,time,json,hashlib,resource,argparse
from publication_build import MODULES
R=Path(__file__).resolve().parent
IMAGE=PIN=OUTPUT=SEED=None
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,o):p.write_text(json.dumps(o,indent=2))
def stop(p):
 if p is not None and p.poll() is None:
  p.terminate()
  try:p.wait(10)
  except subprocess.TimeoutExpired:p.kill();p.wait(10)
def inner():
 from Xlib import display,X
 from PIL import Image
 out=Path('/tmp/work');app=Path('/tmp/app');prefix=out/'prefix'
 resource.setrlimit(resource.RLIMIT_FSIZE,(128*1024*1024,128*1024*1024))
 cookie=os.urandom(16);auth=out/'Xauthority'
 def field(b):return struct.pack('!H',len(b))+b
 def authwrite(n):
  auth.write_bytes(struct.pack('!H',256)+field(os.uname().nodename.encode())+field(n)+field(b'MIT-MAGIC-COOKIE-1')+field(cookie));auth.chmod(0o600)
 authwrite(b'');rd,wr=os.pipe();server=None;env=None;client=None;results={}
 try:
  with (out/'xvfb.log').open('w') as log:server=subprocess.Popen([str(app/'usr/bin/mm1-Xvfb'),'-displayfd',str(wr),'-screen','0','640x480x24','-nolisten','tcp','-noreset','-auth',str(auth)],pass_fds=(wr,),stdout=log,stderr=log)
  os.close(wr);wr=None
  if not select.select([rd],[],[],15)[0]:raise RuntimeError('X readiness timeout')
  n=os.read(rd,64).decode().strip();assert n.isdigit();authwrite(n.encode())
  os.environ.update(DISPLAY=':'+n,XAUTHORITY=str(auth));client=display.Display();root=client.screen().root
  env=dict(os.environ,WINEPREFIX=str(prefix),WINEARCH='win32',WINEDEBUG='-all',WINEDLLOVERRIDES='mscoree,mshtml=')
  bound={'win32u.so':sha(app/'usr/lib/wine-wow64/wine/i386-unix/win32u.so'), 'gdi.exe16':sha(app/'usr/lib/wine-wow64/wine/i386-windows/gdi.exe16')}
  assert bound==MODULES
  save(out/'modules.json',bound)
  stage=prefix/'drive_c/stage.txt'
  def window(title):
   stack=[root]
   while stack:
    w=stack.pop()
    if w.get_wm_name()==title:return w
    stack.extend(w.query_tree().children)
   raise RuntimeError('Owned window missing '+title)
  def image(w,x,y,width,height):
   z=w.get_image(x,y,width,height,X.ZPixmap,0xffffffff);return Image.frombytes('RGB',(width,height),z.data,'raw','BGRX')
  for mode in ('disabled','enabled'):
   folder=out/mode;folder.mkdir();stage.unlink(missing_ok=True)
   env['MM1_FLUSH_GDI_UPLOAD']='1' if mode=='enabled' else '0'
   with (folder/'wine.log').open('w') as log:
    p=subprocess.Popen([str(app/'usr/bin/wine32'),'Z:\\tmp\\work\\fixture.exe'],env=env,stdout=log,stderr=log)
    try:
     start=time.monotonic();seen=set();rows=[]
     while p.poll() is None and time.monotonic()-start<40:
      state=stage.read_text().strip() if stage.exists() else ''
      if state in ('memory','target','finalpump') and state not in seen:
       seen.add(state);time.sleep(.35)
       expected=Image.open(prefix/'drive_c/dc.bmp').convert('RGB');pixels=list(expected.getdata())
       if state=='memory':(folder/'dc.bmp').write_bytes((prefix/'drive_c/dc.bmp').read_bytes())
       ims={'target-window':image(window('Owned Publication Fixture'),0,0,320,240),'target-root':image(root,40,40,320,240),'other-window':image(window('Owned Unrelated Window'),0,0,160,120),'other-root':image(root,400,40,160,120)}
       row={'stage':state,'elapsed':time.monotonic()-start}
       for name,im in ims.items():
        im.save(folder/(state+'-'+name+'.png'));data=list(im.getdata())
        row[name]={'rgb_colors':sorted(set(data)),'mismatch_dc':sum(a!=b for a,b in zip(data,pixels))} if name.startswith('target') else {'rgb_colors':sorted(set(data))}
       rows.append(row)
      time.sleep(.015)
     if p.poll() is None:raise RuntimeError('fixture deadline')
     results[mode]={'exit':p.returncode,'rows':rows,'api':(prefix/'drive_c/api.txt').read_text()};save(out/'results.json',results)
     assert p.returncode==0 and seen=={'memory','target','finalpump'}
    finally:stop(p)
  # Independently check generated DC against source pattern, and both X views.
  for mode,data in results.items():
   expected=Image.open(out/mode/'dc.bmp').convert('RGB')
   for y in range(240):
    for x in range(320):
     v=(0x00df2311 if (x//40)%2 else 0x0013adf1)^(0x00406080 if (y//40)%2 else 0)
     assert expected.getpixel((x,y))==((v>>16)&255,(v>>8)&255,v&255)
   for row in data['rows']:
    for label in ('window','root'):
     target=row['target-'+label];other=row['other-'+label]
     published=row['stage']=='finalpump' or (mode=='enabled' and row['stage']=='target')
     assert target['mismatch_dc']==(0 if published else 76800),(mode,row)
     assert other['rgb_colors']==[(220,20,40)] if row['stage']=='finalpump' else other['rgb_colors']==[(128,128,128)],(mode,row)
  assert results['enabled']['api']==results['disabled']['api']
 finally:
  errors=[]
  try:
   if client:client.close()
  except Exception as exc:errors.append('client.close: '+repr(exc))
  try:
   if env:
    for arg in ('-k','-w'):
     try:
      result=subprocess.run([str(app/'usr/bin/wineserver'),arg],env=env,timeout=15,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
      if result.returncode:errors.append('wineserver '+arg+': '+str(result.returncode))
     except (subprocess.TimeoutExpired,OSError) as exc:errors.append('wineserver '+arg+': '+repr(exc))
  finally:
   try:stop(server)
   except Exception as exc:errors.append('stop(server): '+repr(exc))
   finally:
    for fd in (rd,wr):
     if fd is not None:
      try:os.close(fd)
      except OSError as exc:errors.append('close fd: '+repr(exc))
    save(out/'cleanup.json',{'server_reaped':server is None or server.poll() is not None,'errors':errors})
  if errors:raise RuntimeError('Fixture cleanup failed: '+'; '.join(errors))
 save(out/'verified.json',{'passed':True,'checks':'memory upload untouched; target only publication; unrelated surface pending; launcher-policy gate; window/root match; exact generated DC; API results/errors unchanged'})
 return 0

def outer():
 out=OUTPUT;assert not os.path.lexists(out);assert sha(IMAGE)==PIN;out.mkdir()
 subprocess.run(['i686-w64-mingw32-gcc','-O2','-Wall',str(R/'test_publication_surface.c'),'-lgdi32','-luser32','-o',str(out/'fixture.exe')],check=True)
 subprocess.run(['cp','-a','--reflink=always',str(SEED),str(out/'prefix')],check=True)
 mount=None
 try:
  with (out/'mount.log').open('w') as log:mount=subprocess.Popen([str(IMAGE),'--appimage-mount'],stdout=subprocess.PIPE,stderr=log,text=True)
  if not select.select([mount.stdout],[],[],20)[0]:raise RuntimeError('mount timeout')
  m=Path(mount.stdout.readline().strip());assert m.is_absolute() and (m/'AppRun').is_file()
  cmd=['bwrap','--unshare-all','--die-with-parent','--new-session','--ro-bind','/','/','--tmpfs','/tmp','--dir','/tmp/.X11-unix','--ro-bind',str(m),'/tmp/app','--bind',str(out),'/tmp/work','--proc','/proc','--dev','/dev','--clearenv','--setenv','PATH','/usr/bin:/bin','--setenv','HOME','/tmp/work','--setenv','TMPDIR','/tmp','--setenv','LANG','C.UTF-8','--chdir','/tmp/work','/usr/bin/python3',str(Path(__file__).resolve()),'--inner']
  save(out/'command.json',cmd)
  with (out/'sandbox.log').open('w') as log:code=subprocess.run(cmd,stdout=log,stderr=log,timeout=160).returncode
  print('correctness sandbox exit',code);return code
 finally:
  stop(mount);save(out/'receipt.json',{'baseline_sha256_after':sha(IMAGE),'mount_reaped':mount is None or mount.poll() is not None})
if __name__=='__main__':
 if sys.argv[1:]==['--inner']:sys.exit(inner())
 p=argparse.ArgumentParser(description='Verify destination-only publication in the exact packaged runtime, no module overlays.')
 for n in ('image','output','seed'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--sha256',required=True);a=p.parse_args()
 IMAGE=a.image.resolve();OUTPUT=a.output.absolute();SEED=a.seed.resolve();PIN=a.sha256
 sys.exit(outer())

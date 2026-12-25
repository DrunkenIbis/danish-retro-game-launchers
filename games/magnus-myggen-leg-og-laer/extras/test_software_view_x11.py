"""Real CPU pixel/input tests on two private authenticated X servers."""
import os
import pathlib
import select
import struct
import subprocess
import tempfile
import time
import unittest
from Xlib import X, XK, display, protocol
from Xlib.ext import xtest
from PIL import Image

HERE=pathlib.Path(__file__).resolve().parent

def start_x(path, size, xvfb):
    auth=path/'auth'
    cookie=os.urandom(16)
    def field(b): return struct.pack('!H',len(b))+b
    auth.write_bytes(struct.pack('!H',65535)+field(b'')+field(b'')+field(b'MIT-MAGIC-COOKIE-1')+field(cookie))
    auth.chmod(0o600)
    r,w=os.pipe()
    log=open(path/'xvfb.log','w')
    p=subprocess.Popen([xvfb,'-displayfd',str(w),'-screen','0',size,'-nolisten','tcp','-noreset','-auth',str(auth)],pass_fds=(w,),stdout=log,stderr=log)
    os.close(w)
    try:
        deadline=time.monotonic()+15;number=b''
        while b'\n' not in number and time.monotonic()<deadline:
            if select.select([r],[],[],.1)[0]:
                chunk=os.read(r,64)
                if not chunk:break
                number+=chunk
                if len(number)>64:break
        if b'\n' not in number:raise RuntimeError('Xvfb readiness timeout/EOF')
        n=number.decode().strip()
        if not n.isdigit(): raise RuntimeError('Xvfb failed')
    except BaseException:
        p.terminate();p.wait();raise
    finally: os.close(r);log.close()
    # python-xlib requires an exact local entry (libX11 accepts FamilyWild).
    auth.write_bytes(struct.pack('!H',256)+field(os.uname().nodename.encode())+field(n.encode())+field(b'MIT-MAGIC-COOKIE-1')+field(cookie))
    return p,dict(os.environ,DISPLAY=':'+n,XAUTHORITY=str(auth))

def connect(env):
    old=os.environ.get('XAUTHORITY')
    os.environ['XAUTHORITY']=env['XAUTHORITY']
    try: return display.Display(env['DISPLAY'])
    finally:
        if old is None: os.environ.pop('XAUTHORITY',None)
        else: os.environ['XAUTHORITY']=old

def screenshot(d,w,path):
    g=w.get_geometry(); raw=w.get_image(0,0,g.width,g.height,X.ZPixmap,0xffffffff)
    if raw.depth==8:
        maps=d.screen().root.list_installed_colormaps()
        cmap=maps[0] if maps else d.screen().default_colormap
        colors=cmap.query_colors(list(range(256)))
        im=Image.frombytes('P',(g.width,g.height),raw.data,'raw','P',len(raw.data)//g.height)
        im.putpalette([v for c in colors for v in (c.red>>8,c.green>>8,c.blue>>8)]);im=im.convert('RGB')
    else:im=Image.frombytes('RGB',(g.width,g.height),raw.data,'raw','BGRX')
    im.save(path); return im

def maximize(d,w,on):
    ev=protocol.event.ClientMessage(window=w,client_type=d.intern_atom('_NET_WM_STATE'),data=(32,[1 if on else 0,d.intern_atom('_NET_WM_STATE_MAXIMIZED_VERT'),d.intern_atom('_NET_WM_STATE_MAXIMIZED_HORZ'),1,0]))
    d.screen().root.send_event(ev,event_mask=X.SubstructureRedirectMask|X.SubstructureNotifyMask);d.sync();time.sleep(.6)

def click(d,w,x,y):
    dest=d.screen().root.translate_coords(w,x,y)
    xtest.fake_input(d,X.MotionNotify,x=dest.x,y=dest.y)
    xtest.fake_input(d,X.ButtonPress,1);d.sync();time.sleep(.08)
    xtest.fake_input(d,X.ButtonRelease,1);d.sync();time.sleep(.15)

class ReadinessTests(unittest.TestCase):
    def test_displayfd_digits_and_newline_may_arrive_separately(self):
        with tempfile.TemporaryDirectory() as td:
            p=pathlib.Path(td);fake=p/'fake-Xvfb'
            fake.write_text('#!/usr/bin/env python3\nimport os,sys,time\nfd=int(sys.argv[sys.argv.index("-displayfd")+1])\nos.write(fd,b"77")\ntime.sleep(.2)\nos.write(fd,b"\\n")\n')
            fake.chmod(0o755)
            proc,env=start_x(p,'640x480x24',str(fake))
            self.assertEqual(proc.wait(timeout=3),0,'Parent closed displayfd before newline')
            self.assertEqual(env['DISPLAY'],':77')

@unittest.skipUnless(os.environ.get('MM1_TEST_XVFB'),'Set MM1_TEST_XVFB for real private-X11 tests')
class DisplayTests(unittest.TestCase):
    def test_supervisor_child_exit_and_cleanup(self):
        import sys
        with tempfile.TemporaryDirectory() as td:
            p=pathlib.Path(td)
            subprocess.run(['cc','-O2',str(HERE/'software_view.c'),'-lX11','-ldl','-o',str(p/'view')],check=True)
            (p/'outer').mkdir();server,env=start_x(p/'outer','1280x800x24',os.environ['MM1_TEST_XVFB'])
            env['TMPDIR']=str(p)
            try:
                cmd=[sys.executable,str(HERE/'software_display.py'),'--xvfb',os.environ['MM1_TEST_XVFB'],'--viewer',str(p/'view'),'--',sys.executable,'-c','import time; time.sleep(.5); raise SystemExit(7)']
                result=subprocess.run(cmd,env=env,capture_output=True,text=True,timeout=15)
                self.assertEqual(result.returncode,7,result.stderr)
                self.assertEqual(list(p.glob('mm1-display-*')),[])
            finally:server.terminate();server.wait(timeout=5)

    def test_pixels_maximize_restore_input_and_focus_release(self):
        with tempfile.TemporaryDirectory() as td:
            p=pathlib.Path(td)
            result=subprocess.run(['cc','-O2','-Wall','-Wextra','-Werror',str(HERE/'software_view.c'),'-lX11','-ldl','-o',str(p/'view')],capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            viewer=os.environ.get('MM1_TEST_PACKAGED_VIEWER',str(p/'view'))
            servers=[]; clients=[]; ds=[]
            try:
                for name,size in [('outer','1280x800x24'),('inner','640x480x24')]:
                    (p/name).mkdir(); proc,env=start_x(p/name,size,os.environ['MM1_TEST_XVFB']);servers.append(proc)
                    if name=='outer': outer=env
                    else: inner=env
                d=connect(outer);i=connect(inner);ds=[d,i]
                denied=subprocess.run([viewer,inner['DISPLAY'],str(p/'nonexistent-auth')],env=outer,capture_output=True,text=True,timeout=5)
                self.assertEqual(denied.returncode,1)
                self.assertIn('Cannot open authenticated inner X11 display',denied.stderr)
                wm_env=dict(outer,LD_LIBRARY_PATH=os.environ['MM1_TEST_WM_LIB'],XDG_DATA_DIRS=str(pathlib.Path(os.environ['MM1_TEST_WM']).parent.parent/'share')+':/usr/share')
                wm=subprocess.Popen([os.environ['MM1_TEST_WM'],'--sm-disable'],env=wm_env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);clients.append(wm);time.sleep(.5)
                root=i.screen().root
                fixture=root.create_window(0,0,640,480,0,i.screen().root_depth,X.InputOutput,X.CopyFromParent,background_pixel=0,event_mask=X.ButtonPressMask|X.ButtonReleaseMask|X.KeyPressMask|X.KeyReleaseMask|X.PointerMotionMask)
                fixture.map();fixture.set_input_focus(X.RevertToParent,X.CurrentTime)
                gc=fixture.create_gc()
                for x,y,color in [(0,0,0xff0000),(320,0,0x00ff00),(0,240,0x0000ff),(320,240,0xffffff)]:
                    gc.change(foreground=color);fixture.fill_rectangle(gc,x,y,320,240)
                i.sync()
                v=subprocess.Popen([viewer,inner['DISPLAY'],inner['XAUTHORITY']],env=outer,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True);clients.append(v)
                deadline=time.monotonic()+8;w=None
                while time.monotonic()<deadline:
                    for wid in (d.screen().root.get_full_property(d.intern_atom('_NET_CLIENT_LIST'),X.AnyPropertyType) or type('Empty',(),{'value':[]})()).value:
                        candidate=d.create_resource_object('window',wid)
                        if candidate.get_wm_name()=='Magnus & Myggen - skalerbart vindue':w=candidate
                    if w: break
                    time.sleep(.1)
                self.assertIsNotNone(w,'Presenter did not create its window; status='+str(v.poll())+' '+(v.stderr.read() if v.poll() is not None else 'still running; wm='+str(wm.poll())))
                out=pathlib.Path(os.environ.get('MM1_TEST_EVIDENCE',str(p/'evidence')));out.mkdir(parents=True,exist_ok=True)
                for stage,on in [('normal',False),('maximized',True),('restored',False)]:
                    maximize(d,w,on);g=w.get_geometry()
                    if on:self.assertGreater(g.width,640)
                    else:self.assertEqual((g.width,g.height),(640,480))
                    im=screenshot(d,w,out/(stage+'.png'))
                    rw=min(g.width,g.height*640//480);rh=min(g.height,g.width*480//640);ox=(g.width-rw)//2;oy=(g.height-rh)//2
                    self.assertEqual(im.getpixel((ox+rw//4,oy+rh//4)),(255,0,0))
                    self.assertEqual(im.getpixel((ox+rw*3//4,oy+rh*3//4)),(255,255,255))
                    if ox:self.assertEqual(im.getpixel((0,g.height//2)),(0,0,0))
                    while i.pending_events():i.next_event()
                    click(d,w,ox+rw*3//4,oy+rh*3//4)
                    events=[]
                    while i.pending_events():events.append(i.next_event())
                    presses=[e for e in events if e.type==X.ButtonPress]
                    self.assertTrue(presses,'Click not forwarded')
                    self.assertLessEqual(abs(presses[-1].event_x-480),1)
                    self.assertLessEqual(abs(presses[-1].event_y-360),1)
                key=d.keysym_to_keycode(XK.string_to_keysym('a'))
                xtest.fake_input(d,X.KeyPress,key);d.sync();time.sleep(.1)
                d.screen().root.set_input_focus(X.RevertToParent,X.CurrentTime);d.sync();time.sleep(.1)
                events=[]
                while i.pending_events():events.append(i.next_event())
                self.assertIn(X.KeyPress,[e.type for e in events]);self.assertIn(X.KeyRelease,[e.type for e in events])
                xtest.fake_input(d,X.KeyRelease,key);d.sync()
                w.send_event(protocol.event.ClientMessage(window=w,client_type=d.intern_atom('WM_PROTOCOLS'),data=(32,[d.intern_atom('WM_DELETE_WINDOW'),0,0,0,0])),event_mask=0);d.sync();time.sleep(.2)
                events=[]
                while i.pending_events():events.append(i.next_event())
                self.assertTrue(any(e.type==X.KeyPress and e.detail==i.keysym_to_keycode(XK.string_to_keysym('Escape')) for e in events))
                self.assertIsNone(v.poll(),'Close must request game exit, not destroy it')
            finally:
                for proc in reversed(clients):
                    if proc.poll() is None:proc.terminate()
                    proc.wait(timeout=5)
                    if proc.stdout:proc.stdout.close()
                    if proc.stderr:proc.stderr.close()
                for conn in ds:conn.close()
                for proc in reversed(servers):proc.terminate();proc.wait(timeout=5)

if __name__=='__main__':unittest.main()

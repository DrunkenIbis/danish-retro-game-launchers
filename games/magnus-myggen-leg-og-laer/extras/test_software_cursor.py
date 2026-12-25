"""Real two-server cursor transport fixture; no game assets or host input."""
import ctypes as C
import os
from pathlib import Path
import subprocess
import tempfile
import time
import unittest
from Xlib import X
from Xlib.ext import xtest
from test_software_view_x11 import start_x, connect, screenshot, HERE

class FixesImage(C.Structure):
    _fields_=[('x',C.c_short),('y',C.c_short),('width',C.c_ushort),('height',C.c_ushort),('xhot',C.c_ushort),('yhot',C.c_ushort),('serial',C.c_ulong),('pixels',C.POINTER(C.c_ulong)),('atom',C.c_ulong),('name',C.c_char_p)]
class CursorImage(C.Structure):
    _fields_=[('version',C.c_uint),('size',C.c_uint),('width',C.c_uint),('height',C.c_uint),('xhot',C.c_uint),('yhot',C.c_uint),('delay',C.c_uint),('pixels',C.POINTER(C.c_uint))]
class NativeCursor:
    def __init__(self,env):
        self.x=C.CDLL('libX11.so.6');self.f=C.CDLL('libXfixes.so.3');self.c=C.CDLL('libXcursor.so.1')
        self.x.XOpenDisplay.argtypes=[C.c_char_p];self.x.XOpenDisplay.restype=C.c_void_p
        self.x.XCloseDisplay.argtypes=[C.c_void_p];self.x.XFree.argtypes=[C.c_void_p]
        self.x.XSync.argtypes=[C.c_void_p,C.c_int]
        self.x.XDefineCursor.argtypes=[C.c_void_p,C.c_ulong,C.c_ulong]
        self.x.XFreeCursor.argtypes=[C.c_void_p,C.c_ulong]
        self.f.XFixesGetCursorImage.argtypes=[C.c_void_p];self.f.XFixesGetCursorImage.restype=C.POINTER(FixesImage)
        self.c.XcursorImageLoadCursor.argtypes=[C.c_void_p,C.POINTER(CursorImage)];self.c.XcursorImageLoadCursor.restype=C.c_ulong
        old=os.environ.get('XAUTHORITY');os.environ['XAUTHORITY']=env['XAUTHORITY']
        try:self.d=self.x.XOpenDisplay(env['DISPLAY'].encode())
        finally:
            if old is None:os.environ.pop('XAUTHORITY',None)
            else:os.environ['XAUTHORITY']=old
        assert self.d
    def image(self):
        p=self.f.XFixesGetCursorImage(self.d);assert p
        a=p.contents
        result=dict(x=a.x,y=a.y,width=a.width,height=a.height,xhot=a.xhot,yhot=a.yhot,serial=a.serial,pixels=[v&0xffffffff for v in a.pixels[:a.width*a.height]])
        self.x.XFree(p);return result
    def define(self,w,color,hot):
        # Four quadrants: opaque, premultiplied half alpha, transparent, opaque.
        pixels=(C.c_uint*64)(*[color if x<4 else (0x80800000 if y<4 else 0) for y in range(8) for x in range(8)])
        im=CursorImage(1,8,8,8,*hot,0,pixels)
        cursor=self.c.XcursorImageLoadCursor(self.d,C.byref(im));assert cursor
        self.x.XDefineCursor(self.d,w,cursor);self.x.XFreeCursor(self.d,cursor);self.x.XSync(self.d,0)
    def blank(self,w):
        pixels=(C.c_uint*1)(0);im=CursorImage(1,1,1,1,0,0,0,pixels)
        cursor=self.c.XcursorImageLoadCursor(self.d,C.byref(im));self.x.XDefineCursor(self.d,w,cursor);self.x.XFreeCursor(self.d,cursor);self.x.XSync(self.d,0)
    def close(self):self.x.XCloseDisplay(self.d)

@unittest.skipUnless(os.environ.get('MM1_TEST_XVFB'),'private Xvfb required')
class CursorTests(unittest.TestCase):
    def test_dynamic_cursor_hotspot_alpha_visibility_resize_and_focus(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td);procs=[];conns=[];natives=[]
            try:
                for name,size in [('outer','1280x900x24'),('inner','640x480x24')]:
                    (p/name).mkdir();proc,env=start_x(p/name,size,os.environ['MM1_TEST_XVFB']);procs.append(proc)
                    if name=='outer':outer=env
                    else:inner=env
                d=connect(outer);i=connect(inner);conns=[d,i]
                native=NativeCursor(inner);host=NativeCursor(outer);natives=[native,host]
                fixture=i.screen().root.create_window(0,0,640,480,0,i.screen().root_depth,X.InputOutput,X.CopyFromParent,background_pixel=0x204060,event_mask=X.ButtonPressMask)
                fixture.map();i.sync()
                subprocess.run(['cc','-O2','-Wall','-Wextra','-Werror',str(HERE/'software_view.c'),'-lX11','-ldl','-o',str(p/'view')],check=True)
                viewer=os.environ.get('MM1_TEST_PACKAGED_VIEWER',str(p/'view'))
                v=subprocess.Popen([viewer,inner['DISPLAY'],inner['XAUTHORITY']],env=outer,stdout=subprocess.PIPE,text=True);procs.append(v)
                w=d.create_resource_object('window',int(v.stdout.readline().split()[1]))
                deadline=time.monotonic()+3
                while w.get_attributes().map_state!=X.IsViewable and time.monotonic()<deadline:time.sleep(.02)
                self.assertEqual(w.get_attributes().map_state,X.IsViewable)
                w.set_input_focus(X.RevertToParent,X.CurrentTime);d.sync()
                out=Path(os.environ.get('MM1_CURSOR_EVIDENCE',p/'evidence'));out.mkdir(parents=True,exist_ok=True)
                for width,height in [(640,480),(1280,900),(640,480),(801,603)]:
                    w.configure(width=width,height=height);d.sync();time.sleep(.15)
                    rw=min(width,height*640//480);rh=min(height,width*480//640);ox=(width-rw)//2;oy=(height-rh)//2
                    px=width//2;py=height//2
                    xtest.fake_input(d,X.MotionNotify,x=px,y=py);d.sync()
                    for color,hot in [(0xff00ff00,(1,2)),(0xff0000ff,(5,6))]:
                        native.define(fixture.id,color,hot);time.sleep(.15)
                        im=screenshot(d,w,out/f'{width}x{height}-{hot[0]}.png')
                        # Cursor's opaque column at xhot-relative position.
                        left=px-hot[0]*rw//640;top=py-hot[1]*rh//480
                        expected=(0,255,0) if color==0xff00ff00 else (0,0,255)
                        self.assertEqual(im.getpixel((left+rw//640,top+rh//480)),expected,'Original inner cursor missing/wrong hotspot')
                        self.assertEqual(im.getpixel((left+6*rw//640,top+rh//480)),(144,32,48),'premultiplied alpha')
                        self.assertEqual(im.getpixel((left+6*rw//640,top+6*rh//480)),(32,64,96),'transparent cursor pixel')
                        self.assertFalse(any(host.image()['pixels']),'Host duplicate cursor not suppressed')
                    native.blank(fixture.id);time.sleep(.15)
                    self.assertEqual(screenshot(d,w,out/'hidden.png').getpixel((px,py)),(32,64,96))
                    native.define(fixture.id,0xff00ff00,(1,2));time.sleep(.1)
                    d.screen().root.set_input_focus(X.RevertToParent,X.CurrentTime);d.sync();time.sleep(.15)
                    self.assertEqual(screenshot(d,w,out/'unfocused.png').getpixel((px,py)),(32,64,96))
                    self.assertTrue(any(host.image()['pixels']),'Host cursor must return on focus loss')
                    w.set_input_focus(X.RevertToParent,X.CurrentTime);d.sync()
                    if ox:
                        xtest.fake_input(d,X.MotionNotify,x=1,y=py);d.sync();time.sleep(.15)
                        self.assertTrue(any(host.image()['pixels']),'Letterbox must retain host cursor')
                    # Clip the original sprite to the content; never paint in bars.
                    xtest.fake_input(d,X.MotionNotify,x=ox,y=oy);d.sync();time.sleep(.15)
                    edge=screenshot(d,w,out/'edge.png')
                    self.assertEqual(edge.getpixel((ox,oy)),(0,255,0))
                    if ox:self.assertEqual(edge.getpixel((ox-1,oy)),(0,0,0))
                    if oy:self.assertEqual(edge.getpixel((ox,oy-1)),(0,0,0))
                    # Move outside the window and prove the old software cursor erased.
                    w.configure(width=640,height=480);d.sync();time.sleep(.1)
                    xtest.fake_input(d,X.MotionNotify,x=1000,y=800);d.sync();time.sleep(.15)
                    self.assertEqual(screenshot(d,w,out/'left-window.png').getpixel((0,0)),(32,64,96))
                    self.assertTrue(any(host.image()['pixels']))
            finally:
                for n in natives:n.close()
                for c in conns:c.close()
                for proc in reversed(procs):
                    if proc.poll() is None:proc.terminate()
                    proc.wait(timeout=5)
                    if proc.stdout:proc.stdout.close()
if __name__=='__main__':unittest.main()

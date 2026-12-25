"""Real private X11 regression: palette updates without bitmap redraw."""
import os,pathlib,subprocess,tempfile,time,unittest
from Xlib import X
from test_software_view_x11 import start_x,connect,screenshot,HERE
@unittest.skipUnless(os.environ.get('MM1_TEST_XVFB'),'Explicit private Xvfb required')
class IndexedPaletteTests(unittest.TestCase):
 def test_colormap_change_recolours_existing_indices(self):
  with tempfile.TemporaryDirectory() as td:
   p=pathlib.Path(td);servers=[];displays=[];viewer=None
   try:
    subprocess.run(['cc','-O2','-Wall','-Wextra','-Werror',str(HERE/'software_view.c'),'-lX11','-ldl','-o',str(p/'view')],check=True)
    envs=[]
    for name,size in [('outer','1000x800x24'),('inner','640x480x8')]:
     (p/name).mkdir();proc,env=start_x(p/name,size,os.environ['MM1_TEST_XVFB']);servers.append(proc);envs.append(env)
    d=connect(envs[0]);i=connect(envs[1]);displays=[d,i]
    cmap=i.screen().root.create_colormap(i.screen().root_visual,X.AllocAll)
    def colour(r,g,b):cmap.store_colors([{'pixel':1,'red':r,'green':g,'blue':b,'flags':X.DoRed|X.DoGreen|X.DoBlue}]);i.sync()
    colour(65535,0,0)
    fixture=i.screen().root.create_window(0,0,640,480,0,8,X.InputOutput,i.screen().root_visual,background_pixel=1,colormap=cmap)
    fixture.map();cmap.install_colormap();i.sync()
    self.assertEqual(screenshot(i,fixture,p/'inner-red.png').getpixel((100,100)),(255,0,0))
    viewer=subprocess.Popen([str(p/'view'),envs[1]['DISPLAY'],envs[1]['XAUTHORITY']],env=envs[0],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    time.sleep(.8)
    self.assertIsNone(viewer.poll(),'Indexed presenter exited: '+(viewer.stderr.read() if viewer.poll() is not None else ''))
    w=next(w for w in d.screen().root.query_tree().children if w.get_wm_name()=='Magnus & Myggen - skalerbart vindue')
    self.assertEqual(screenshot(d,w,p/'red.png').getpixel((100,100)),(255,0,0))
    colour(0,0,65535);time.sleep(.4)
    self.assertEqual(screenshot(d,w,p/'blue.png').getpixel((100,100)),(0,0,255),'Palette-only change must update unchanged index pixels')
    w.configure(width=1000,height=700);d.sync();time.sleep(.4)
    im=screenshot(d,w,p/'scaled.png');self.assertEqual(im.getpixel((0,350)),(0,0,0));self.assertEqual(im.getpixel((500,350)),(0,0,255))
   finally:
    if viewer:
     if viewer.poll() is None:viewer.terminate()
     viewer.wait(timeout=5);viewer.stdout.close();viewer.stderr.close()
    for d in displays:d.close()
    for proc in reversed(servers):proc.terminate();proc.wait(timeout=5)
if __name__=='__main__':unittest.main()

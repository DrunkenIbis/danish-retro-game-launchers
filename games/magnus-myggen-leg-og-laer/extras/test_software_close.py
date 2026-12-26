"""Private real-WM tests: graceful close, native fallback, scoped cleanup."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from Xlib import X
from test_software_view_x11 import start_x, connect, click, screenshot

HERE=Path(__file__).resolve().parent

@unittest.skipUnless(os.environ.get('MM1_TEST_XVFB'), 'Set private Xvfb/Openbox paths')
class CloseTests(unittest.TestCase):
    def run_case(self, force):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td);(p/'outer').mkdir()
            subprocess.run(['cc','-O2','-Wall','-Wextra','-Werror',str(HERE/'software_view.c'),'-lX11','-ldl','-o',str(p/'view')],check=True)
            server,env=start_x(p/'outer','1024x768x24',os.environ['MM1_TEST_XVFB'])
            wm=supervisor=d=None
            try:
                wm_env=dict(env,LD_LIBRARY_PATH=os.environ['MM1_TEST_WM_LIB'],XDG_DATA_DIRS=str(Path(os.environ['MM1_TEST_WM']).parent.parent/'share')+':/usr/share')
                wm=subprocess.Popen([os.environ['MM1_TEST_WM'],'--sm-disable'],env=wm_env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
                d=connect(env)
                deadline=time.monotonic()+5
                while time.monotonic()<deadline:
                    if d.screen().root.get_full_property(d.intern_atom('_NET_SUPPORTING_WM_CHECK'),X.AnyPropertyType):break
                    time.sleep(.05)
                self.assertIsNone(wm.poll())
                env.update(MM1_RUNTIME_DIR=str(p));env.pop('WINESERVER',None);env.pop('WINEPREFIX',None)
                fixture=p/'child.py'
                fixture.write_text('import os,signal,time\nfrom pathlib import Path\nsignal.signal(signal.SIGTERM,signal.SIG_IGN)\np=Path('+repr(str(p))+')\n(p/"pid").write_text(str(os.getpid()))\nwhile not (p/"finish").exists():time.sleep(.02)\nraise SystemExit(7)\n')
                supervisor=subprocess.Popen([sys.executable,str(HERE/'software_display.py'),'--xvfb',os.environ['MM1_TEST_XVFB'],'--viewer',str(p/'view'),'--',sys.executable,str(fixture)],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
                w=None;deadline=time.monotonic()+10
                while time.monotonic()<deadline:
                    prop=d.screen().root.get_full_property(d.intern_atom('_NET_CLIENT_LIST'),X.AnyPropertyType)
                    for wid in prop.value if prop else []:
                        candidate=d.create_resource_object('window',wid)
                        if candidate.get_wm_name()=='Magnus & Myggen - skalerbart vindue':w=candidate
                    if w is not None and (p/'pid').exists():break
                    time.sleep(.05)
                self.assertIsNotNone(w)
                # _NET_CLIENT_LIST can precede mapping/frame placement. Do not
                # click an initial/being-moved decoration under build load.
                deadline=time.monotonic()+5
                while time.monotonic()<deadline:
                    if w.get_attributes().map_state==X.IsViewable and w.query_tree().parent.id!=d.screen().root.id:break
                    time.sleep(.05)
                time.sleep(.5)
                pid=int((p/'pid').read_text())
                def close():
                    frame=w.query_tree().parent;g=frame.get_geometry()
                    click(d,frame,g.width-12,10);time.sleep(.7)
                close()
                self.assertIsNone(supervisor.poll(),'First X must preserve game quit/save flow')
                close()
                im=screenshot(d,w,p/'confirmation.png')
                self.assertEqual(im.getpixel((48,176)),(238,238,238),'Repeated WM close must show independent native confirmation')
                # Another titlebar X is never implicit consent to discard work.
                close()
                self.assertIsNone(supervisor.poll(),'Repeated X must not auto-confirm force close')
                click(d,w,20,20)
                self.assertIsNone(supervisor.poll(),'Click outside confirmation must not close')
                # While the fallback is visible, the game can still exit normally.
                if force:
                    started=time.monotonic();click(d,w,150,280)
                    output=supervisor.communicate(timeout=14)[0]
                    self.assertEqual(supervisor.returncode,75,output)
                    self.assertIn('unsaved progress may be lost',output)
                    self.assertLess(time.monotonic()-started,12)
                else:
                    click(d,w,490,280)
                    self.assertIsNone(supervisor.poll(),'Cancel must leave the game alive')
                    im=screenshot(d,w,p/'cancelled.png')
                    self.assertNotEqual(im.getpixel((48,176)),(238,238,238))
                    (p/'finish').touch()
                    output=supervisor.communicate(timeout=10)[0]
                    self.assertEqual(supervisor.returncode,7,output)
                    self.assertNotIn('unsaved progress may be lost',output)
                self.assertFalse(Path('/proc',str(pid)).exists(),'Owned child must be reaped')
                self.assertEqual(list(p.glob('mm1-display-*')),[])
            finally:
                if supervisor is not None:
                    if supervisor.poll() is None:
                        supervisor.terminate()
                        try:supervisor.wait(timeout=12)
                        except subprocess.TimeoutExpired:supervisor.kill();supervisor.wait(timeout=3)
                    if supervisor.stdout:supervisor.stdout.close()
                if d:d.close()
                for proc in (wm,server):
                    if proc is not None and proc.poll() is None:proc.terminate();proc.wait(timeout=5)

    def test_repeated_wm_close_can_force_unresponsive_child(self):
        self.run_case(True)

    def test_native_close_cancel_preserves_normal_child_exit(self):
        self.run_case(False)

if __name__=='__main__':unittest.main()

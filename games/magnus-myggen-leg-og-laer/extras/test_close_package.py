"""Safety gates for the no-copy close-fix packaging entry point."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
HERE=Path(__file__).resolve().parent
class BuildCloseTests(unittest.TestCase):
    def test_refuses_existing_output_before_work(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td);out=p/'accepted.AppImage';out.write_bytes(b'preserve')
            args=[sys.executable,str(HERE/'build_close_appimage.py'),'--base','/missing','--base-image','/missing','--work',str(p/'work'),'--output',str(out),'--tool','/missing']
            result=subprocess.run(args,capture_output=True,text=True)
            self.assertNotEqual(result.returncode,0)
            self.assertIn('Refusing existing output',result.stderr)
            self.assertEqual(out.read_bytes(),b'preserve')
            self.assertFalse((p/'work').exists())
    def test_refuses_dangling_output_symlink(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td);out=p/'accepted.AppImage';out.symlink_to(p/'missing-target')
            result=subprocess.run([sys.executable,str(HERE/'build_close_appimage.py'),'--base','/missing','--base-image','/missing','--work',str(p/'work'),'--output',str(out),'--tool','/missing'],capture_output=True,text=True)
            self.assertNotEqual(result.returncode,0)
            self.assertIn('Refusing existing output',result.stderr)
            self.assertTrue(out.is_symlink())
            self.assertFalse((p/'work').exists())
if __name__=='__main__':unittest.main()

"""Packaging regressions only: no import-time legacy game automation."""
import importlib.util
import json
from pathlib import Path
import subprocess
import unittest
from test_appimage import AppRunTests, HERE

class SoftwareAppRunTests(AppRunTests):
    def install_display_fixture(self):
        (self.app/'SOFTWARE-SCALING.enabled').write_text('experimental\n')
        for name in ('mm1-Xvfb','mm1-software-view'):
            p=self.app/'usr/bin'/name;p.write_text('#!/bin/sh\nexit 0\n');p.chmod(0o755)
        (self.recipe/'extras/software_display.py').write_text('import json,os,sys,subprocess\nfrom pathlib import Path\nPath(os.environ["MM1_RUNTIME_DIR"],"display-call.json").write_text(json.dumps(sys.argv[1:]))\nraise SystemExit(subprocess.call(sys.argv[sys.argv.index("--")+1:]))\n')

    def test_marker_routes_to_private_display(self):
        self.install_display_fixture()
        result=self.run_app();self.assertEqual(result.returncode,0,result.stderr)
        p=self.state/'display-call.json'
        self.assertTrue(p.exists(),'Software artifact must actually invoke the display supervisor')
        args=json.loads(p.read_text())
        self.assertEqual(args[:5],['--xvfb',str(self.app/'usr/bin/mm1-Xvfb'),'--viewer',str(self.app/'usr/bin/mm1-software-view'),'--'])
        self.assertEqual(args[5],str(self.recipe/'launch.sh'))

    def test_missing_display_fails_closed(self):
        self.install_display_fixture();(self.app/'usr/bin/mm1-Xvfb').unlink()
        result=self.run_app()
        self.assertNotEqual(result.returncode,0)
        self.assertIn('display bundle',result.stderr)
        self.assertFalse((self.state/'runs').exists())

    def test_software_default_state_is_separate(self):
        self.install_display_fixture();self.env.pop('MM1_APPIMAGE_STATE_DIR')
        self.env['XDG_DATA_HOME']=str(self.root/'xdg')
        result=self.run_app();self.assertEqual(result.returncode,0,result.stderr)
        self.assertTrue((self.root/'xdg/magnus-myggen-leg-og-laer-experimental-software-scaling/runs').exists())
        self.assertFalse((self.root/'xdg/magnus-myggen-leg-og-laer-experimental').exists())

class DisplayBundleTests(unittest.TestCase):
    def test_build_refuses_existing_output_without_touching_it(self):
        import os,tempfile
        script=HERE/'build_software_appimage.sh'
        self.assertTrue(script.exists(),'Missing reproducible software-scaling build entry point')
        with tempfile.TemporaryDirectory() as td:
            p=Path(td);out=p/'existing.AppImage';out.write_bytes(b'preserve')
            env=dict(os.environ,BASE_APPDIR=str(p/'base'),XVFB_BIN='/missing',APPDIR=str(p/'new-app'),OUTPUT_APPIMAGE=str(out))
            result=subprocess.run(['bash',str(script)],env=env,capture_output=True,text=True)
            self.assertNotEqual(result.returncode,0)
            self.assertIn('Refusing to overwrite',result.stderr)
            self.assertEqual(out.read_bytes(),b'preserve')
            self.assertFalse((p/'new-app').exists())

    def test_build_rejects_extracted_wine_inf_timestamp_drift(self):
        import os,tempfile
        with tempfile.TemporaryDirectory() as td:
            p=Path(td);base=p/'base'
            (base/'usr/share/wine').mkdir(parents=True);(base/'game/seed').mkdir(parents=True)
            inf=base/'usr/share/wine/wine.inf';inf.write_text('fixture');os.utime(inf,(2,2))
            (base/'game/seed/.update-timestamp').write_text('1\n')
            env=dict(os.environ,BASE_APPDIR=str(base),XVFB_BIN='/missing',APPDIR=str(p/'app'),OUTPUT_APPIMAGE=str(p/'new.AppImage'),CACHE_DIR=str(p/'cache'),DIST_DIR=str(p/'dist'))
            result=subprocess.run(['bash',str(HERE/'build_software_appimage.sh'),'--appdir-only'],env=env,capture_output=True,text=True)
            self.assertNotEqual(result.returncode,0)
            self.assertIn('wine.inf timestamp',result.stderr)
            self.assertFalse((p/'app').exists())

    def test_xvfb_path_relocation_is_narrow_and_fail_closed(self):
        script=HERE/'bundle_software_display.py'
        self.assertTrue(script.exists(),'Missing portable display bundler')
        spec=importlib.util.spec_from_file_location('display_bundle',script)
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        blob=b'ELF-fixture\x00/usr/bin\x00other-path\x00'
        result=module.relocate_xkbcomp(blob)
        self.assertEqual(len(result),len(blob))
        self.assertEqual(result,b'ELF-fixture\x00.\x00\x00\x00\x00\x00\x00\x00\x00other-path\x00')
        for bad in (b'no path',blob+blob):
            with self.assertRaises(ValueError):module.relocate_xkbcomp(bad)

if __name__=='__main__':unittest.main()

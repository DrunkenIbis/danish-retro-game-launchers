import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import appimage_support as support

HERE = Path(__file__).resolve().parent


class AppRunTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.app = self.root/'Read Only AppDir'
        self.state = self.root/'state'
        self.recipe = self.app/'recipe/games/magnus-myggen-leg-og-laer'
        (self.recipe/'extras').mkdir(parents=True)
        shutil.copyfile(HERE/'appimage_support.py', self.recipe/'extras/appimage_support.py')
        shutil.copyfile(HERE/'AppRun', self.app/'AppRun')
        self.app.joinpath('AppRun').chmod(0o755)
        for rel in ('game/seed/dosdevices', 'game/seed/drive_c/MM1', 'game/fonts', 'game/cdrom', 'usr/bin'):
            (self.app/rel).mkdir(parents=True)
        (self.app/'game/seed/system.reg').write_text('#arch=win32\n')
        (self.app/'game/seed/user.reg').write_text('"font"="Z:\\\\mnt\\\\runtime\\\\fonts\\\\LiberationSans-Regular.ttf"\n')
        (self.app/'game/cdrom/MAGNUS.EXE').write_text('fixture')
        for name in ('wine32', 'wineserver'):
            p = self.app/'usr/bin'/name
            p.write_text('#!/bin/sh\nexit 99\n')
            p.chmod(0o755)
        p = self.recipe/'launch.sh'
        p.write_text('''#!/bin/bash
set -eu
[[ $MM1_FONT_SCOPE == 0 && $MM1_USE_LOOP_CDROM == 0 ]]
[[ $MM1_WINE_BIN == */usr/bin/wine32 ]]
[[ $WINEPREFIX == "$MM1_RUNTIME_DIR/wineprefix32" ]]
[[ -f $FONTCONFIG_FILE ]]
echo ran >> "$MM1_RUNTIME_DIR/runs"
''')
        p.chmod(0o755)
        for p in (self.app/'game').rglob('*'):
            p.chmod(p.stat().st_mode & ~0o222)
        self.env = dict(os.environ, MM1_APPIMAGE_STATE_DIR=str(self.state), MM1_WINE_BIN='/wrong/host/wine', WINEPREFIX='/wrong/host/prefix')

    def tearDown(self):
        for p in self.root.rglob('*'):
            if not p.is_symlink():
                p.chmod(p.stat().st_mode | 0o700)
        self.tmp.cleanup()

    def run_app(self):
        return subprocess.run([str(self.app/'AppRun')], env=self.env, capture_output=True, text=True)

    def test_seed_readonly_reuse_and_font_relocation(self):
        result = self.run_app()
        self.assertEqual(result.returncode, 0, result.stderr)
        marker = self.state/'wineprefix32/drive_c/MM1/save'
        marker.write_text('keep')
        self.assertEqual(self.run_app().returncode, 0)
        self.assertEqual(marker.read_text(), 'keep')
        self.assertEqual((self.state/'runs').read_text(), 'ran\nran\n')
        self.assertEqual((self.state/'wineprefix32/dosdevices/d:').resolve(), self.app/'game/cdrom')
        self.assertNotIn('mnt', (self.state/'wineprefix32/user.reg').read_text())
        self.assertIn('mnt', (self.app/'game/seed/user.reg').read_text())
        self.assertFalse((self.app/'game/seed/dosdevices/d:').exists())

    def test_missing_bundle_fails_closed(self):
        (self.app/'usr/bin/wine32').unlink()
        result = self.run_app()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('fallback is forbidden', result.stderr)
        self.assertFalse((self.state/'runs').exists())

    def test_incomplete_state_rejected(self):
        (self.state/'wineprefix32').mkdir(parents=True)
        self.assertIn('Incomplete state', self.run_app().stderr)

    def test_xdg_default(self):
        self.env.pop('MM1_APPIMAGE_STATE_DIR')
        self.env['XDG_DATA_HOME'] = str(self.root/'xdg')
        result = self.run_app()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.root/'xdg/magnus-myggen-leg-og-laer-experimental/runs').is_file())

    def test_overlap_refused_before_resource_check(self):
        with self.assertRaisesRegex(SystemExit, 'overlap'):
            support.preflight(self.root/'runtime', self.root, self.root/'dist', self.root/'cache', HERE)


class LibrariesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        self.app = self.root/'Read Only AppDir'
        self.binary = self.app/'usr/bin/wine32'
        self.binary.parent.mkdir(parents=True)
        self.binary.write_bytes(b'\x7fELF\x02')

    def test_internal_dependency_path_with_spaces_accepted(self):
        dep = self.app/'lib64/private libs/libexample.so'
        output = f'\tlibexample.so => {dep} (0x00007f1234000000)\n'
        result = subprocess.CompletedProcess([], 0, stdout=output, stderr='')
        with patch.object(support.subprocess, 'run', return_value=result) as run:
            support.libraries(self.app)
        run.assert_called_once()
        self.assertEqual(run.call_args.args[0][-1], str(self.binary))
        self.assertEqual((self.app/'dependency-audit.txt').read_text(),
                         'usr/bin/wine32\n' + output)

    def test_outside_dependency_path_with_spaces_rejected(self):
        dep = self.root/'Read Only AppDir outside/libexample.so'
        output = f'\tlibexample.so => {dep} (0x00007f1234000000)\n'
        result = subprocess.CompletedProcess([], 0, stdout=output, stderr='')
        with patch.object(support.subprocess, 'run', return_value=result):
            with self.assertRaises(SystemExit) as error:
                support.libraries(self.app)
        self.assertEqual(str(error.exception),
                         f'Host dependency leak: {self.binary}: {dep}')
        self.assertFalse((self.app/'dependency-audit.txt').exists())


if __name__ == '__main__':
    unittest.main()

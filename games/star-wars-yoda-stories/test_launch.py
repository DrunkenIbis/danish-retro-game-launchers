import os
from pathlib import Path
import subprocess
import tempfile
import unittest

HERE = Path(__file__).resolve().parent

class LauncherTests(unittest.TestCase):
    def test_dry_run_uses_private_paths_without_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, RETRO_GAME_SOURCE_DIR=tmp + '/source space',
                       RETRO_GAME_RUNTIME_DIR=tmp + '/runtime space', WINEPREFIX='/wrong/prefix')
            result = subprocess.run(['bash', str(HERE / 'launch.sh'), 'dry-run'],
                                    env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(tmp + '/source space/star-wars-yoda-stories/YODA.iso', result.stdout)
            self.assertIn(tmp + '/runtime space/star-wars-yoda-stories/wineprefix32', result.stdout)
            self.assertNotIn('/wrong/prefix', result.stdout)
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_missing_media_fails_before_prefix_creation(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, YODA_ISO=tmp + '/missing.iso', YODA_RUNTIME_DIR=tmp + '/runtime')
            result = subprocess.run(['bash', str(HERE / 'launch.sh'), 'prepare'],
                                    env=env, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('ISO mangler', result.stderr)
            self.assertFalse((Path(tmp) / 'runtime').exists())

    def test_existing_install_launches_with_isolated_wine_environment(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            runtime = root / 'runtime space'
            game = runtime / 'wineprefix32/drive_c/Program Files/LucasArts/Yoda'
            game.mkdir(parents=True)
            (game / 'Yodesk.exe').write_bytes(b'fixture')
            (game / 'yodesk.dta').write_bytes(b'fixture')
            (runtime / 'wineprefix32/system.reg').write_text('fixture')
            runner = root / 'bin'
            runner.mkdir()
            wine = runner / 'wine'
            wine.write_text('#!/bin/bash\nprintf "%s\\n" "$WINEPREFIX" "$WINEARCH" "$WINEDLLOVERRIDES" "$PWD" "$*" >> "$TEST_LOG"\n')
            wine.chmod(0o755)
            server = runner / 'wineserver'
            server.write_text('#!/bin/bash\nexit 0\n')
            server.chmod(0o755)
            log = root / 'calls'
            env = dict(os.environ, YODA_RUNTIME_DIR=str(runtime), YODA_WINE_BIN=str(wine),
                       YODA_ISO=str(root / 'absent.iso'), TEST_LOG=str(log),
                       WINEPREFIX='/wrong', WINEARCH='win64', WINEDLLOVERRIDES='bad=n')
            result = subprocess.run(['bash', str(HERE / 'launch.sh')], env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            output = log.read_text()
            self.assertIn(str(runtime / 'wineprefix32'), output)
            self.assertIn('win32', output)
            self.assertIn('Yodesk.exe', output)
            self.assertIn(str(game), output)
            self.assertNotIn('/wrong', output)
            self.assertNotIn('bad=n', output)

    def test_prepare_rejects_wrong_image_before_wine(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            iso = root / 'wrong.iso'
            iso.write_bytes(b'not this game')
            env = dict(os.environ, YODA_ISO=str(iso), YODA_RUNTIME_DIR=str(root / 'runtime'))
            result = subprocess.run(['bash', str(HERE / 'launch.sh'), 'prepare'], env=env,
                                    capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('SHA256', result.stderr)
            self.assertFalse((root / 'runtime/wineprefix32').exists())

    def test_cd_free_refuses_unprepared_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, YODA_CD_FREE_RUNTIME_DIR=tmp + '/absent')
            result = subprocess.run(['bash', str(HERE / 'launch_cd_free.sh')], env=env,
                                    capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('CD-fri kopi mangler', result.stderr)
            self.assertFalse((Path(tmp) / 'absent').exists())

if __name__ == '__main__':
    unittest.main()

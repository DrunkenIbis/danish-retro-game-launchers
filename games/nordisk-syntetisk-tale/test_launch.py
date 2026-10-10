import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

HERE = Path(__file__).resolve().parent

class LauncherTests(unittest.TestCase):
    def test_native_msi_override_and_isolated_prefix(self):
        with tempfile.TemporaryDirectory(prefix='nst-test-') as td:
            root = Path(td)
            runtime = root / 'runtime with spaces'
            prefix = runtime / 'prefix-ge'
            app = prefix / 'drive_c/Program Files/NST/ReadIT'
            app.mkdir(parents=True)
            (app / 'ReadIT.exe').touch()
            (prefix / 'system.reg').touch()
            system = prefix / 'drive_c/windows/system32'
            system.mkdir(parents=True)
            for dll in ('msi.dll', 'msihnd.dll', 'msimsg.dll'):
                (system / dll).touch()
            runner = root / 'runner'
            runner.mkdir()
            wine = runner / 'wine'
            # Fixture helper only: launcher environment is tested independently
            # from the hash-gated binary preparation integration test.
            python_stub = runner / 'python3'
            python_stub.write_text('#!/bin/sh\nexit 0\n')
            python_stub.chmod(0o755)
            wine.write_text('#!/usr/bin/python3\nimport os,json\nfrom pathlib import Path\nPath(os.environ["CAPTURE"]).write_text(json.dumps({k:os.environ[k] for k in ["WINEPREFIX","WINEARCH","WINEDLLOVERRIDES"]}))\n')
            wine.chmod(0o755)
            server = runner / 'wineserver'
            server.write_text('#!/bin/sh\nexit 0\n')
            server.chmod(0o755)
            env = os.environ.copy()
            env['PATH'] = str(runner) + os.pathsep + env['PATH']
            env.update(NST_RUNTIME_DIR=str(runtime), NST_WINE_BIN=str(wine), CAPTURE=str(root / 'capture.json'), WINEPREFIX='/wrong', WINEDLLOVERRIDES='wrong')
            subprocess.run(['bash', str(HERE / 'launch.sh')], env=env, check=True)
            result = json.loads((root / 'capture.json').read_text())
            self.assertEqual(result['WINEPREFIX'], str(prefix))
            self.assertEqual(result['WINEARCH'], 'win32')
            self.assertIn('msi,msihnd,msimsg=n', result['WINEDLLOVERRIDES'])

if __name__ == '__main__':
    unittest.main()

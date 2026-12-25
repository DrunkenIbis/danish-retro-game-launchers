"""Private corpus tests of the shipped helper and wrapper; Wine is stubbed."""
import os
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest
SOURCE = Path(os.environ.get('MM1_TEST_SOURCE', '/home/test/magnus-myggen-leg-og-laer-reimplementation/local/original-user-test/cd/MAGNUS.EXE'))
from prepare_exe import prepare, OUTPUT_SHA256
from experimental_patch import PatchError, sha256

HERE = Path(__file__).resolve().parent

class PrepareTests(unittest.TestCase):
    def test_existing_prepared_copy_migrates_without_touching_backup(self):
        from experimental_patch import patch_bytes
        from prepare_exe import prepared_baseline
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'MAGNUS.EXE'
            raw=SOURCE.read_bytes()
            legacy,_=patch_bytes(prepared_baseline(raw))
            path.write_bytes(legacy)
            backup=path.with_name('MAGNUS.EXE.original');backup.write_bytes(raw)
            prepare(path,'0x2400')
            self.assertEqual(sha256(path.read_bytes()),OUTPUT_SHA256)
            self.assertEqual(backup.read_bytes(),raw)
            self.assertEqual(prepare(path,'0x2400'),'already prepared')

    def test_original_backup_idempotence_and_rejection(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'MAGNUS.EXE'
            raw = bytearray(SOURCE.read_bytes())
            struct.pack_into('<H', raw, 0xc0, 0x100)
            path.write_bytes(raw)
            prepare(path, '0x2400')
            self.assertEqual(sha256(path.read_bytes()), OUTPUT_SHA256)
            self.assertEqual(path.with_name('MAGNUS.EXE.original').read_bytes(), raw)
            self.assertEqual(prepare(path, '0x2400'), 'already prepared')
            with self.assertRaises(PatchError): prepare(path, '0x8000')
            path.write_bytes(b'wrong revision')
            with self.assertRaises(PatchError): prepare(path, '0x2400')
            self.assertEqual(path.read_bytes(), b'wrong revision')
            self.assertEqual(path.with_name('MAGNUS.EXE.original').read_bytes(), raw)

    def test_wrapper_prepare_and_launch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cd = root/'cd'; cd.mkdir()
            (cd/'MAGNUS.EXE').write_bytes(SOURCE.read_bytes())
            prefix = root/'prefix'; prefix.mkdir()
            (prefix/'system.reg').touch()
            wine = root/'wine'
            wine.write_text('#!/bin/sh\nprintf "%s|%s|%s\\n" "$PWD" "$MM1_EXE_HEAP" "$*" >> "$CALLS"\n')
            wine.chmod(0o755)
            server = root/'wineserver'
            server.write_text('#!/bin/sh\nexit 0\n')
            server.chmod(0o755)
            env = {k:v for k,v in os.environ.items() if not k.startswith(('MM1_', 'WINE'))}
            env.update(MM1_WINE_BIN=str(wine), MM1_WINEPREFIX=str(prefix), MM1_RUNTIME_DIR=str(root/'runtime'), MM1_CD_DIR=str(cd), MM1_USE_LOOP_CDROM='0', MM1_CENTER_WINDOW='0', CALLS=str(root/'calls'))
            env['MM1_FONT_SCOPE'] = '0'  # Font helper has separate tests.
            launch = str(HERE.parent/'launch.sh')
            result = subprocess.run([launch,'--prepare-only'], env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            installed = prefix/'drive_c/MM1'
            self.assertEqual(sha256((installed/'MAGNUS.EXE').read_bytes()), OUTPUT_SHA256)
            for ini in [installed/'MAGNUS.INI', prefix/'drive_c/windows/MAGNUS.INI', prefix/'drive_c/MAGNUS.INI']:
                self.assertEqual(ini.read_bytes(), b'[MAGNUS]\r\nPath=C:\\MM1\r\n')
            self.assertIn(b'set gCDDrive = "D"', (installed/'LINGO.INI').read_bytes())
            self.assertNotIn('winevdm', (root/'calls').read_text())
            result = subprocess.run([launch], env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            calls = (root/'calls').read_text()
            self.assertIn('reg add HKLM\\Software\\Wine\\Drives /v d: /d cdrom /f', calls)
            self.assertIn(str(installed)+'|0x2400|C:\\windows\\system32\\winevdm.exe --app-name C:\\MM1\\MAGNUS.EXE C:\\MM1\\MAGNUS.EXE', calls)
            # Desktop mode must retain the explicit Win16 loader and wait owner.
            (root/'calls').write_text('')
            env['MM1_NO_VIRTUAL_DESKTOP'] = '0'
            result = subprocess.run([launch], env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('start /exec explorer /desktop=MagnusMyggenLegOgLaer,640x480 C:\\windows\\system32\\winevdm.exe --app-name C:\\MM1\\MAGNUS.EXE C:\\MM1\\MAGNUS.EXE', (root/'calls').read_text())
            env.pop('MM1_NO_VIRTUAL_DESKTOP')
            # Exercise actual shared installer dispatch with a stub image lister.
            (root/'7z').write_text('#!/bin/sh\nfor p in MAGNUS.EXE MMSYS.DLL MAGNUS0.DXR MAGNUS1.DXR MMB01.DXR VFW/SETUP.EXE; do printf "Path = %s\\n" "$p"; done\n')
            (root/'7z').chmod(0o755)
            iso = root/'own.iso'; iso.touch()
            env['PATH'] = str(root)+os.pathsep+env['PATH']
            for flag in ['--no-launch', '--prepare-only']:
                (root/'calls').write_text('')
                result = subprocess.run([str(HERE.parent/'install.sh'), '--existing', '--iso', str(iso), flag], env=env, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn('Prepared installed tree', result.stdout)
                self.assertNotIn('winevdm', (root/'calls').read_text())

if __name__ == '__main__': unittest.main()

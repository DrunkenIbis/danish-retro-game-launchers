"""Integration test using privately supplied original media, never committed."""
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

HERE = Path(__file__).resolve().parent

class PrepareTests(unittest.TestCase):
    @unittest.skipUnless(os.environ.get('NST_TEST_SETUP'), 'Set NST_TEST_SETUP to original setup.exe')
    def test_extract_original_msi_into_private_prefix(self):
        helper = HERE / 'prepare_native_msi.py'
        self.assertTrue(helper.is_file(), 'reproducible native MSI helper missing')
        with tempfile.TemporaryDirectory(prefix='nst-prepare-') as td:
            prefix = Path(td) / 'prefix'
            system = prefix / 'drive_c/windows/system32'
            system.mkdir(parents=True)
            (prefix / 'system.reg').touch()
            subprocess.run(['python', str(helper), '--setup', os.environ['NST_TEST_SETUP'], '--prefix', str(prefix), '--server', '/bin/true'], check=True)
            for name in ['msi.dll', 'msihnd.dll', 'msimsg.dll']:
                self.assertTrue((system / name).read_bytes().startswith(b'MZ'))
            first = hashlib.sha256((system / 'msi.dll').read_bytes()).hexdigest()
            subprocess.run(['python', str(helper), '--setup', os.environ['NST_TEST_SETUP'], '--prefix', str(prefix), '--server', '/bin/true'], check=True)
            self.assertEqual(first, hashlib.sha256((system / 'msi.dll').read_bytes()).hexdigest())

if __name__ == '__main__':
    unittest.main()

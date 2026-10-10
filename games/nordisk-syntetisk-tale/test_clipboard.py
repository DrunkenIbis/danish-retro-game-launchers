import os
from pathlib import Path
import tempfile
import unittest
from prepare_clipboard import prepare, patched_bytes, OFFSET, AFTER

class ClipboardTests(unittest.TestCase):
    def test_unknown_version_is_rejected(self):
        with self.assertRaises(ValueError):
            patched_bytes(b'not the original executable')

    @unittest.skipUnless(os.environ.get('NST_TEST_EXE'), 'Set NST_TEST_EXE to original installed ReadIT.exe')
    def test_original_preserved_exact_patch_and_repeatability(self):
        original = Path(os.environ['NST_TEST_EXE']).read_bytes()
        with tempfile.TemporaryDirectory(prefix='nst-clipboard-') as td:
            app = Path(td)
            source = app / 'ReadIT.exe'
            source.write_bytes(original)
            result = prepare(app)
            actual = result.read_bytes()
            self.assertEqual(actual[:OFFSET], original[:OFFSET])
            self.assertEqual(actual[OFFSET:OFFSET+6], AFTER)
            self.assertEqual(actual[OFFSET+6:], original[OFFSET+6:])
            self.assertEqual(source.read_bytes(), original)
            self.assertEqual(prepare(app), result)
            result.write_bytes(b'unexpected existing file')
            with self.assertRaises(ValueError):
                prepare(app)

if __name__ == '__main__':
    unittest.main()

"""Fail-closed subtitle pair and non-overwrite publication tests."""
import importlib.util
import pathlib
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent

class SubtitleTests(unittest.TestCase):
    def load(self):
        path = HERE / 'subtitle_build.py'
        self.assertTrue(path.is_file(), 'Canonical subtitle build helper is missing')
        spec = importlib.util.spec_from_file_location('subtitle_build', path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    def test_pair_rejects_missing_second_module(self):
        mod = self.load()
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            (root/'gdi.exe16').write_bytes(b'wrong')
            with self.assertRaises((ValueError, FileNotFoundError)):
                mod.verify_pair(root)

    def test_pair_rejects_changed_bytes(self):
        mod = self.load()
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            for name in mod.MODULES:
                (root/name).write_bytes(b'wrong')
            with self.assertRaises(ValueError):
                mod.verify_pair(root)

    def test_source_rejects_wrong_bytes(self):
        mod = self.load()
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            for name in mod.SOURCES:
                p = root/name
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(b'wrong')
            with self.assertRaises(ValueError):
                mod.verify_sources(root)

    def test_refuses_file_and_dangling_symlink(self):
        mod = self.load()
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            target = root/'existing'
            target.write_bytes(b'preserve')
            link = root/'dangling'
            link.symlink_to(root/'absent')
            for path in (target, link):
                with self.assertRaises(ValueError):
                    mod.require_new(path)
            self.assertEqual(target.read_bytes(), b'preserve')
            self.assertTrue(link.is_symlink())

    def test_no_overlapping_outputs(self):
        mod = self.load()
        with self.assertRaises(ValueError):
            mod.require_disjoint([pathlib.Path('/a'), pathlib.Path('/a/b')])

if __name__ == '__main__':
    unittest.main()

"""Explicit, side-effect-free package policy regression allowlist."""
from pathlib import Path
import tempfile
import unittest
import importlib.util

HERE=Path(__file__).resolve().parent
class PublicationTests(unittest.TestCase):
    def load(self):
        spec=importlib.util.spec_from_file_location('publication_build',HERE/'publication_build.py')
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        return module
    def test_refuses_overwrite_and_dangling_link(self):
        module=self.load()
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'old';p.write_bytes(b'preserve');link=Path(td)/'link';link.symlink_to(Path(td)/'absent')
            for target in (p,link):
                with self.assertRaises(ValueError):module.require_new(target)
            self.assertEqual(p.read_bytes(),b'preserve')
    def test_rejects_wrong_module_pair(self):
        module=self.load()
        with tempfile.TemporaryDirectory() as td:
            for name in module.MODULES:(Path(td)/name).write_bytes(b'wrong')
            with self.assertRaises(ValueError):module.verify_pair(Path(td))
    def test_rejects_overlapping_paths(self):
        module=self.load()
        with self.assertRaises(ValueError):module.require_disjoint([Path('/a'),Path('/a/b')])
    def test_production_patch_has_no_diagnostic_controls(self):
        patch=(HERE/'wine-11.21-mm1-upload-publication.patch').read_text()
        for forbidden in ('MM1PUB','PUBLICATION_ARM','access(', 'fprintf(', 'mm1_publication_log', 'flush_window_surfaces('):
            self.assertNotIn(forbidden,patch)
        self.assertIn('window_surface_add_ref( surface )',patch)
        self.assertIn('RtlSetLastWin32Error( saved_error )',patch)
        self.assertLess(patch.index('release_dc_ptr( dc );'),patch.index('window_surface_flush( surface );'))
    def test_launcher_sets_game_scoped_policy(self):
        s=(HERE/'AppRun').read_text()
        self.assertIn('export MM1_FLUSH_GDI_UPLOAD=1',s)
        self.assertNotIn('PUBLICATION_ARM',s)
        self.assertNotIn('MM1_PUBLICATION_FLUSH_UPLOAD',s)
if __name__=='__main__':unittest.main()

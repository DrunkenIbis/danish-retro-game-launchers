"""Original-corpus structural tests, not game acceptance."""
import unittest
from pathlib import Path
from scene_transition_edit import transform, locate

def original_metadata():
    p=Path('/home/test/magnus-myggen-leg-og-laer-reimplementation/local/original-user-test/cd/MAGNUS.EXE')
    b=p.read_bytes()
    return b,locate(b,9),None

class EditTests(unittest.TestCase):
    def test_inert_roundtrip_and_single_parameter(self):
        data, offset, _ = original_metadata()
        self.assertEqual(transform(data, disable=False), data)
        changed = transform(data)
        self.assertEqual(len(data), len(changed))
        self.assertEqual([i for i,(a,b) in enumerate(zip(data,changed)) if a!=b],[offset])
        self.assertEqual((data[offset],changed[offset]),(9,0))
    def test_unknown_revision_rejected(self):
        data, _, _=original_metadata()
        with self.assertRaises(ValueError): transform(data+b'changed')
    def test_repeated_application_is_idempotent(self):
        data, _, _=original_metadata()
        self.assertEqual(transform(transform(data)),transform(data))
if __name__=='__main__': unittest.main()

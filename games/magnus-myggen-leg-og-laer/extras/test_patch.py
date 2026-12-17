"""Offline corpus and fail-closed regression tests; no Wine/UI."""
import importlib.util
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
import os
CORPUS = Path(os.environ.get('MM1_TEST_CORPUS', HERE.parents[2] / 'local/analysis/mm1-installer'))
SOURCE = Path(os.environ.get('MM1_TEST_EXE', CORPUS / 'transition-shortpath/prefix/drive_c/MM1/MAGNUS.EXE'))

class PatchTests(unittest.TestCase):
    def test_exclusive_file_output(self):
        import experimental_patch as p
        import tempfile
        self.assertTrue(hasattr(p, 'patch_file'), 'exclusive file writer missing')
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
            out = Path(tmp) / 'experimental.exe'
            before = SOURCE.read_bytes()
            report = p.patch_file(SOURCE, out)
            self.assertEqual(p.sha256(out.read_bytes()), report['output_sha256'])
            with self.assertRaises((p.PatchError, FileExistsError)):
                p.patch_file(SOURCE, out)
            with self.assertRaises((p.PatchError, FileExistsError)):
                p.patch_file(SOURCE, SOURCE)
            self.assertEqual(SOURCE.read_bytes(), before)

    def test_baseline_decode(self):
        import experimental_patch as p
        raw = SOURCE.read_bytes()
        self.assertEqual(p.sha256(raw), p.SOURCE_SHA256)
        decoded, consumed, origins = p.decode_segment(raw)
        self.assertEqual(len(decoded), 5836)
        self.assertEqual(consumed, 3786)
        self.assertEqual(p.sha256(decoded), p.DECODED_SHA256)
        self.assertEqual(decoded[0x1277:0x127a], bytes.fromhex('a3220f'))
        self.assertEqual(origins[0x1277:0x127a], [3035, 3036, 3037])
        self.assertEqual([origins.count(i) for i in [3035, 3036, 3037]], [1, 1, 1])

    def test_wrong_hash(self):
        import experimental_patch as p
        raw = bytearray(SOURCE.read_bytes())
        raw[-1] ^= 1
        with self.assertRaisesRegex(p.PatchError, 'SHA-256 mismatch'):
            p.patch_bytes(bytes(raw))

    def test_wrong_bytes(self):
        import experimental_patch as p
        raw = SOURCE.read_bytes()
        decoded, _, origins = p.decode_segment(raw)
        with self.assertRaisesRegex(p.PatchError, 'decoded instruction'):
            p.validate_mapping(raw, decoded[:0x1277] + b'xxx' + decoded[0x127a:], origins)
        altered = raw[:0x30d5d] + b'xxx' + raw[0x30d60:]
        with self.assertRaisesRegex(p.PatchError, 'compressed literal'):
            p.validate_mapping(altered, decoded, origins)

    def test_wrong_mapping_and_nonunique_origin(self):
        import experimental_patch as p
        raw = SOURCE.read_bytes()
        decoded, _, origins = p.decode_segment(raw)
        wrong = origins.copy()
        wrong[0x1277] += 1
        with self.assertRaisesRegex(p.PatchError, 'origin mapping'):
            p.validate_mapping(raw, decoded, wrong)
        wrong = origins.copy()
        wrong[0] = 3035
        with self.assertRaisesRegex(p.PatchError, 'not unique'):
            p.validate_mapping(raw, decoded, wrong)
        wrong_raw = bytearray(raw)
        wrong_raw[0xb0+0x32] = 4
        with self.assertRaisesRegex(p.PatchError, 'table mapping'):
            p.decode_segment(wrong_raw)

    def test_existing_symlinks_hardlinks_and_sentinel(self):
        import experimental_patch as p
        import os
        import tempfile
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
            root = Path(tmp)
            sentinel = root/'sentinel'
            sentinel.write_bytes(b'keep')
            link = root/'link'
            link.symlink_to(SOURCE)
            dangling = root/'dangling'
            dangling.symlink_to(root/'absent')
            hard = root/'hard'
            os.link(SOURCE, hard)
            for path in (sentinel, link, dangling, hard):
                with self.subTest(path=path.name):
                    with self.assertRaises(p.PatchError):
                        p.patch_file(SOURCE, path)
            self.assertEqual(sentinel.read_bytes(), b'keep')
            self.assertFalse((root/'absent').exists())

    def test_cli_and_invalid_no_output(self):
        import experimental_patch as p
        import json
        import subprocess
        import sys
        import tempfile
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
            root = Path(tmp)
            output = root/'new.exe'
            command = [sys.executable, '-B', str(HERE/'experimental_patch.py'), str(SOURCE), str(output)]
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)['output_sha256'], p.sha256(output.read_bytes()))
            retry = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(retry.returncode, 1)
            invalid = root/'invalid'
            invalid.write_bytes(b'not an executable')
            command[-2:] = [str(invalid), str(root/'never-created')]
            rejected = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(rejected.returncode, 1)
            self.assertIn('SHA-256 mismatch', rejected.stderr)
            self.assertFalse((root/'never-created').exists())

    def test_decoder_analytical_literals_overlap_and_errors(self):
        from optload_codec import Decoder
        # MSB-first control bits in little-endian words; 011111 + 0x82 terminates.
        self.assertEqual(Decoder(bytes.fromhex('00be 41 82')).run(), (b'A', 4, [2]))
        self.assertEqual(Decoder(bytes.fromhex('c087 41 00 82')).run(), (b'AAA', 5, [2, 2, 2]))
        for stream in (b'', b'\x00', bytes.fromhex('0000 00')):
            with self.subTest(stream=stream.hex()):
                with self.assertRaises(ValueError):
                    Decoder(stream).run()

    def test_retained_runtime_site_and_codec_copy(self):
        import experimental_patch as p
        runtime = (CORPUS/'error-status1/segment-062.bin').read_bytes()
        self.assertEqual(p.sha256(runtime), 'a38e66fd8940b85c982db3f80e7c2b7d5d88abd3821647bea48defbfa2646206')
        self.assertEqual(len(runtime), 5837)
        self.assertEqual(runtime[0x1277:0x127a], bytes.fromhex('a3220f'))
        self.assertEqual((HERE/'optload_codec.py').read_bytes(), (CORPUS/'optload_codec.py').read_bytes())

    def test_exact_patch(self):
        self.assertIsNotNone(importlib.util.find_spec('experimental_patch'), 'patch helper not implemented')
        import experimental_patch as p
        original = SOURCE.read_bytes()
        patched, report = p.patch_bytes(original)
        self.assertEqual(len(original), len(patched))
        self.assertEqual([i for i, (a, b) in enumerate(zip(original, patched)) if a != b],
                         [0x30d5d, 0x30d5e, 0x30d5f])
        self.assertEqual(patched[0x30d5d:0x30d60], b'\x90' * 3)
        self.assertEqual(report['decoded_changed_offsets'], [0x1277, 0x1278, 0x1279])

if __name__ == '__main__':
    unittest.main()
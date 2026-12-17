import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET
from prepare_fonts import prepare

class FontTests(unittest.TestCase):
    def test_isolated_config_and_idempotence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root/'source.ttf'; src.write_bytes(b'local font fixture')
            def match(args, **kw):
                return args[-1].split(':')[0]+'\n'+str(src)+'\n'
            runtime = root/'runtime & fonts'
            (runtime/'fonts').mkdir(parents=True)
            obsolete = runtime/'fonts/LiberationMono-Regular.ttf'
            obsolete.write_bytes(b'old collection fixture')
            with patch('prepare_fonts.subprocess.check_output', side_effect=match) as mocked:
                config = prepare(runtime)
                self.assertEqual(config, prepare(runtime))
                self.assertEqual(mocked.call_count, 8)
                self.assertTrue(all(call.args[0][-1].startswith('Liberation Sans:') for call in mocked.call_args_list))
            self.assertFalse(obsolete.exists())
            tree = ET.parse(config)
            entry = tree.find('dir')
            assert entry is not None
            self.assertEqual(entry.text, str(config.parent/'fonts'))
            self.assertFalse(tree.findall('include'))
            self.assertEqual((config.parent/'fonts/source.ttf').read_bytes(), src.read_bytes())
    def test_missing_family_refused(self):
        with tempfile.TemporaryDirectory() as tmp, patch('prepare_fonts.subprocess.check_output', return_value='Other\n/not/a/font\n'):
            with self.assertRaises(RuntimeError): prepare(tmp)
            self.assertFalse((Path(tmp)/'fonts.conf').exists())

if __name__ == '__main__': unittest.main()

import unittest
import software_display
class DepthTests(unittest.TestCase):
 def test_default_unchanged(self):self.assertEqual(software_display.inner_depth({}),'24')
 def test_indexed_opt_in(self):self.assertEqual(software_display.inner_depth({'MM1_INNER_DEPTH':'8'}),'8')
 def test_other_values_rejected(self):
  with self.assertRaises(ValueError):software_display.inner_depth({'MM1_INNER_DEPTH':'16'})

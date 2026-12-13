import unittest
from impl import compress_string

class TestHiddenCases(unittest.TestCase):
    def test_single_space(self):
        self.assertEqual(compress_string(' '), ' 1')
    
    def test_mixed_spaces_and_chars(self):
        self.assertEqual(compress_string('a  b'), 'a1 2b1')
    
    def test_trailing_spaces(self):
        self.assertEqual(compress_string('aa  '), 'a2 2')
    
    def test_leading_spaces(self):
        self.assertEqual(compress_string('  aa'), ' 2a2')
    
    def test_multiple_space_groups(self):
        self.assertEqual(compress_string('   a   '), ' 3a1 3')
    
    def test_newlines(self):
        self.assertEqual(compress_string('a\n\n'), 'a1\n2')
    
    def test_tabs(self):
        self.assertEqual(compress_string('a\t\t'), 'a1\t2')

if __name__ == '__main__':
    unittest.main()
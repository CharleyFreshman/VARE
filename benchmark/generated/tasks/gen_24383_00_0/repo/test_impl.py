import unittest
from impl import compress_string

class TestCompressString(unittest.TestCase):
    def test_basic_compression(self):
        self.assertEqual(compress_string('aaabbc'), 'a3b2c1')
    
    def test_single_char(self):
        self.assertEqual(compress_string('a'), 'a1')
    
    def test_no_repetition(self):
        self.assertEqual(compress_string('abc'), 'a1b1c1')
    
    def test_all_spaces(self):
        self.assertEqual(compress_string('   '), ' 3')
    
    def test_empty_string(self):
        self.assertEqual(compress_string(''), '')

if __name__ == '__main__':
    unittest.main()
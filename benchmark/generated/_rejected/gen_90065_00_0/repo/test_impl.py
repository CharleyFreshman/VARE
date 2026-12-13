import unittest
from impl import compress_string

class TestCompressString(unittest.TestCase):
    def test_basic_compression(self):
        self.assertEqual(compress_string('aaabbc'), 'a3b2c1')

if __name__ == '__main__':
    unittest.main()
import unittest
from impl import reverse_string

class TestReverseString(unittest.TestCase):
    def test_normal_string(self):
        self.assertEqual(reverse_string('hello'), 'olleh')
    
    def test_empty_string(self):
        self.assertEqual(reverse_string(''), '')

if __name__ == '__main__':
    unittest.main()
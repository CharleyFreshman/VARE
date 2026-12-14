import unittest
from impl import reverse_string

class TestHiddenReverseString(unittest.TestCase):
    def test_single_char(self):
        self.assertEqual(reverse_string('a'), 'a')
    
    def test_two_chars(self):
        self.assertEqual(reverse_string('ab'), 'ba')
    
    def test_palindrome(self):
        self.assertEqual(reverse_string('aba'), 'aba')

if __name__ == '__main__':
    unittest.main()
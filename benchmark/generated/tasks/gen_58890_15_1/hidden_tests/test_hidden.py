import unittest
from impl import reverse_string

class TestHidden(unittest.TestCase):
    def test_single_char(self):
        self.assertEqual(reverse_string('a'), 'a')

    def test_palindrome(self):
        self.assertEqual(reverse_string('aba'), 'aba')

    def test_none_input(self):
        self.assertIsNone(reverse_string(None))

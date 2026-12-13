import unittest
from impl import compress_string

class TestHidden(unittest.TestCase):
    def test_single_char(self):
        self.assertEqual(compress_string('a'), 'a1')

    def test_all_same(self):
        self.assertEqual(compress_string('aaaa'), 'a4')

    def test_no_repeats(self):
        self.assertEqual(compress_string('abc'), 'a1b1c1')

    def test_empty_string(self):
        self.assertEqual(compress_string(''), '')

    def test_trailing_repeats(self):
        self.assertEqual(compress_string('aabbb'), 'a2b3')

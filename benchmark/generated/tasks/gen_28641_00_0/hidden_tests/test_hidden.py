import unittest
from impl import count_words

class TestHidden(unittest.TestCase):
    def test_single_character(self):
        result = count_words('a')
        self.assertEqual(result, {'a': 1})

    def test_whitespace_only(self):
        result = count_words('   ')
        self.assertEqual(result, {})

    def test_multiple_spaces(self):
        result = count_words('a  b   c')
        self.assertEqual(result, {'a': 1, 'b': 1, 'c': 1})

    def test_punctuation_words(self):
        result = count_words('hello, world!')
        self.assertEqual(result, {'hello,': 1, 'world!': 1})

    def test_numbers(self):
        result = count_words('123 456 123')
        self.assertEqual(result, {'123': 2, '456': 1})

if __name__ == '__main__':
    unittest.main()
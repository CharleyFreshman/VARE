import unittest
from impl import count_words

class TestHiddenCases(unittest.TestCase):
    def test_mixed_punctuation_and_words(self):
        result = count_words('hello, world!')
        self.assertEqual(result, {'hello,': 1, 'world!': 1})

    def test_unicode_text(self):
        result = count_words('café café')
        self.assertEqual(result, {'café': 2})

    def test_multiple_punctuation(self):
        result = count_words('test... test!!!')
        self.assertEqual(result, {'test...': 1, 'test!!!': 1})

    def test_punctuation_only(self):
        result = count_words('... !!!')
        self.assertEqual(result, {})

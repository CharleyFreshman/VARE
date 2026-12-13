import unittest
from impl import count_words

class TestHiddenCases(unittest.TestCase):
    def test_punctuation_only(self):
        result = count_words("... !!!")
        self.assertEqual(result, {})

    def test_whitespace_only(self):
        result = count_words("   \t\n  ")
        self.assertEqual(result, {})

    def test_mixed_punctuation_words(self):
        result = count_words("hello... world!!")
        self.assertEqual(result, {"hello...": 1, "world!!": 1})

    def test_only_punctuation_and_spaces(self):
        result = count_words("... !!! ...")
        self.assertEqual(result, {})

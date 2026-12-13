import unittest
from impl import count_words

class TestHiddenCases(unittest.TestCase):
    def test_single_character_word(self):
        result = count_words("a a b")
        self.assertEqual(result, {"a": 2, "b": 1})

    def test_mixed_punctuation_and_words(self):
        result = count_words("hello, world!")
        self.assertEqual(result, {"hello,": 1, "world!": 1})

    def test_multiple_spaces(self):
        result = count_words("hello   world")
        self.assertEqual(result, {"hello": 1, "world": 1})

    def test_none_input(self):
        result = count_words(None)
        self.assertIsNone(result)

    def test_unicode_text(self):
        result = count_words("café café")
        self.assertEqual(result, {"café": 2})

if __name__ == "__main__":
    unittest.main()
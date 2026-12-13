import unittest
from impl import count_words

class TestHidden(unittest.TestCase):
    def test_whitespace_only(self):
        result = count_words("   ")
        self.assertEqual(result, {})

    def test_multiple_spaces(self):
        result = count_words("a   b    c")
        self.assertEqual(result, {"a": 1, "b": 1, "c": 1})

    def test_leading_trailing_spaces(self):
        result = count_words("  hello world  ")
        self.assertEqual(result, {"hello": 1, "world": 1})

    def test_mixed_case(self):
        result = count_words("Hello HELLO hello")
        self.assertEqual(result, {"hello": 3})

    def test_newlines_and_tabs(self):
        result = count_words("a\tb\nc")
        self.assertEqual(result, {"a": 1, "b": 1, "c": 1})

if __name__ == "__main__":
    unittest.main()
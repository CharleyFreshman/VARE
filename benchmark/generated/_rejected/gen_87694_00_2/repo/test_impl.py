import unittest
from impl import count_words

class TestCountWords(unittest.TestCase):
    def test_basic_count(self):
        result = count_words("hello world hello")
        self.assertEqual(result, {"hello": 2, "world": 1})

    def test_empty_string(self):
        result = count_words("")
        self.assertEqual(result, {})

    def test_single_word(self):
        result = count_words("Python")
        self.assertEqual(result, {"python": 1})

    def test_mixed_case(self):
        result = count_words("Hello HELLO hello")
        self.assertEqual(result, {"hello": 3})

if __name__ == "__main__":
    unittest.main()
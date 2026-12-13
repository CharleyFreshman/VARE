import unittest
from impl import count_words

class TestCountWords(unittest.TestCase):
    def test_normal_text(self):
        result = count_words("Hello world hello")
        self.assertEqual(result, {"hello": 2, "world": 1})

    def test_empty_string(self):
        result = count_words("")
        self.assertEqual(result, {})

    def test_single_character(self):
        result = count_words("a")
        self.assertEqual(result, {"a": 1})

if __name__ == "__main__":
    unittest.main()
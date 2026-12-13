import unittest
from impl import count_words

class TestCountWords(unittest.TestCase):
    def test_normal_text(self):
        result = count_words("hello world hello")
        self.assertEqual(result, {"hello": 2, "world": 1})

    def test_empty_string(self):
        result = count_words("")
        self.assertEqual(result, {})

    def test_punctuation_only(self):
        result = count_words("!!! ... ???")
        self.assertEqual(result, {})

if __name__ == "__main__":
    unittest.main()
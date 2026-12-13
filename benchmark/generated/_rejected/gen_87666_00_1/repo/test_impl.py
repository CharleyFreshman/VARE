import unittest
from impl import count_words

class TestCountWords(unittest.TestCase):
    def test_simple_words(self):
        self.assertEqual(count_words('hello world'), {'hello': 1, 'world': 1})

    def test_repeated_words(self):
        self.assertEqual(count_words('cat dog cat'), {'cat': 2, 'dog': 1})

    def test_empty_string(self):
        self.assertEqual(count_words(''), {})

if __name__ == '__main__':
    unittest.main()
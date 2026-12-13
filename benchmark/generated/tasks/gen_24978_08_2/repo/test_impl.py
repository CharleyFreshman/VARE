import unittest
from impl import normalize_path

class TestNormalizePath(unittest.TestCase):
    def test_simple_path(self):
        self.assertEqual(normalize_path('/a/b/c'), '/a/b/c')

    def test_parent_directory(self):
        self.assertEqual(normalize_path('/usr/../bin'), '/bin')

    def test_parent_from_root(self):
        self.assertEqual(normalize_path('/../a'), '/a')

    def test_current_directory(self):
        self.assertEqual(normalize_path('/./a/./b'), '/a/b')

    def test_empty_path(self):
        self.assertEqual(normalize_path(''), '/')

if __name__ == '__main__':
    unittest.main()

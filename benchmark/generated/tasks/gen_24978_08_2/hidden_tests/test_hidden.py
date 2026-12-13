import unittest
from impl import normalize_path

class TestHiddenNormalizePath(unittest.TestCase):
    def test_multiple_parent_from_root(self):
        self.assertEqual(normalize_path('/../../a'), '/a')

    def test_deep_parent_from_root(self):
        self.assertEqual(normalize_path('/a/../../b'), '/b')

    def test_parent_with_current(self):
        self.assertEqual(normalize_path('/a/./../b'), '/b')

    def test_only_parents(self):
        self.assertEqual(normalize_path('/..'), '/')

    def test_only_parents_multiple(self):
        self.assertEqual(normalize_path('/../../..'), '/')

    def test_complex_path(self):
        self.assertEqual(normalize_path('/a/b/../c/./d/../e'), '/a/c/e')

    def test_parent_with_siblings(self):
        self.assertEqual(normalize_path('/a/b/../../c'), '/c')

    def test_root_path(self):
        self.assertEqual(normalize_path('/'), '/')

    def test_trailing_slash(self):
        self.assertEqual(normalize_path('/a/b/'), '/a/b')

    def test_double_slash(self):
        self.assertEqual(normalize_path('//a//b'), '/a/b')

if __name__ == '__main__':
    unittest.main()

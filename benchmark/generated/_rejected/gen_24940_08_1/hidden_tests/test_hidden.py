import unittest
from impl import normalize_path

class TestHidden(unittest.TestCase):
    def test_deep_parent(self):
        self.assertEqual(normalize_path('/a/b/c/d/../../../e'), '/a/e')

    def test_parent_with_current(self):
        self.assertEqual(normalize_path('/a/./b/../c'), '/a/c')

    def test_multiple_parent_from_root(self):
        self.assertEqual(normalize_path('/../../a/b'), '/a/b')

    def test_consecutive_parent(self):
        self.assertEqual(normalize_path('/a/b/../..'), '/')

    def test_trailing_parent(self):
        self.assertEqual(normalize_path('/a/b/..'), '/a')

    def test_only_parent(self):
        self.assertEqual(normalize_path('/..'), '/')

    def test_complex_path(self):
        self.assertEqual(normalize_path('/a/b/c/../d/./e/../f'), '/a/b/d/f')

if __name__ == '__main__':
    unittest.main()
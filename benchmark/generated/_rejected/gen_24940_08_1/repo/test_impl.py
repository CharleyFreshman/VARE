import unittest
from impl import normalize_path

class TestNormalizePath(unittest.TestCase):
    def test_simple_path(self):
        self.assertEqual(normalize_path('/usr/bin'), '/usr/bin')

    def test_current_directory(self):
        self.assertEqual(normalize_path('/usr/./bin'), '/usr/bin')

    def test_parent_directory(self):
        self.assertEqual(normalize_path('/usr/local/../bin'), '/bin')

    def test_multiple_parent(self):
        self.assertEqual(normalize_path('/a/b/c/../../d'), '/a/d')

    def test_parent_from_root(self):
        self.assertEqual(normalize_path('/../a'), '/a')

if __name__ == '__main__':
    unittest.main()
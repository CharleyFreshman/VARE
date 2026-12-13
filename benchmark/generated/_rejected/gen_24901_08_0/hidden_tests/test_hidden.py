import unittest
from impl import normalize_path

class TestHidden(unittest.TestCase):
    def test_windows_parent_traversal(self):
        self.assertEqual(normalize_path('C:\\..\\Windows'), 'C:/Windows')
    
    def test_windows_root_parent(self):
        self.assertEqual(normalize_path('C:\\..'), 'C:/')
    
    def test_deep_parent_traversal(self):
        self.assertEqual(normalize_path('/a/b/c/../../d'), '/a/d')
    
    def test_parent_at_start(self):
        self.assertEqual(normalize_path('../../usr'), '../../usr')
    
    def test_windows_multiple_parent(self):
        self.assertEqual(normalize_path('C:\\a\\..\\..\\b'), 'C:/b')
    
    def test_windows_current_dir(self):
        self.assertEqual(normalize_path('C:\\Current\\.\\User'), 'C:/Current/User')
    
    def test_windows_backslash_only(self):
        self.assertEqual(normalize_path('\\\\'), '/')
    
    def test_complex_windows_path(self):
        self.assertEqual(normalize_path('D:\\Project\\..\\Docs\\file.txt'), 'D:/Docs/file.txt')
    
    def test_parent_from_root(self):
        self.assertEqual(normalize_path('/..'), '/')
    
    def test_windows_root_with_parent(self):
        self.assertEqual(normalize_path('C:\\..\\..'), 'C:/..')

if __name__ == '__main__':
    unittest.main()
import unittest
from impl import normalize_path

class TestNormalizePath(unittest.TestCase):
    def test_basic_unix_path(self):
        self.assertEqual(normalize_path('/usr/local/bin'), '/usr/local/bin')
    
    def test_windows_style_path(self):
        self.assertEqual(normalize_path('C:\\Users\\Admin'), 'C:/Users/Admin')
    
    def test_current_directory(self):
        self.assertEqual(normalize_path('./file.txt'), 'file.txt')
    
    def test_parent_directory(self):
        self.assertEqual(normalize_path('/usr/local/../bin'), '/bin')
    
    def test_empty_path(self):
        self.assertEqual(normalize_path(''), '.')
    
    def test_multiple_slashes(self):
        self.assertEqual(normalize_path('//usr///local//'), '/usr/local')

if __name__ == '__main__':
    unittest.main()
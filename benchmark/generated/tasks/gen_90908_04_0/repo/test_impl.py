import unittest
from impl import calculate_cursor, get_pagination_info

class TestPagination(unittest.TestCase):
    def test_normal_pagination(self):
        # 正常分页场景
        self.assertEqual(calculate_cursor(1, 10, 25), 0)
        self.assertEqual(calculate_cursor(2, 10, 25), 10)
        self.assertEqual(calculate_cursor(3, 10, 25), 20)
        
        info = get_pagination_info(1, 10, 25)
        self.assertEqual(info['cursor'], 0)
        self.assertEqual(info['total_pages'], 3)
        self.assertTrue(info['has_next'])
        self.assertFalse(info['has_prev'])

if __name__ == '__main__':
    unittest.main()
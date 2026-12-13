import unittest
from impl import calculate_cursor, get_pagination_info

class TestHiddenPagination(unittest.TestCase):
    def test_zero_total_items(self):
        # 总项目数为0的边界情况
        self.assertEqual(calculate_cursor(1, 10, 0), 0)
        self.assertEqual(calculate_cursor(2, 10, 0), 0)
        
        info = get_pagination_info(1, 10, 0)
        self.assertEqual(info['cursor'], 0)
        self.assertEqual(info['total_pages'], 0)
        self.assertFalse(info['has_next'])
        self.assertFalse(info['has_prev'])

    def test_page_exceeds_total(self):
        # 页码超过总页数的边界情况
        self.assertEqual(calculate_cursor(5, 10, 25), 20)  # 总页数为3
        self.assertEqual(calculate_cursor(10, 5, 12), 10)  # 总页数为3

    def test_exact_page_boundary(self):
        # 精确边界情况
        self.assertEqual(calculate_cursor(3, 10, 30), 20)  # 正好3页
        info = get_pagination_info(3, 10, 30)
        self.assertFalse(info['has_next'])
        self.assertTrue(info['has_prev'])

    def test_small_page_size(self):
        # 小分页大小
        self.assertEqual(calculate_cursor(1, 1, 5), 0)
        self.assertEqual(calculate_cursor(2, 1, 5), 1)
        self.assertEqual(calculate_cursor(5, 1, 5), 4)

if __name__ == '__main__':
    unittest.main()
import unittest
from impl import get_retry_delay

class TestGetRetryDelay(unittest.TestCase):
    def test_basic_exponential(self):
        """测试基本的指数退避"""
        self.assertEqual(get_retry_delay(1), 1)  # 1 * 2^0 = 1
        self.assertEqual(get_retry_delay(2), 2)  # 1 * 2^1 = 2
        self.assertEqual(get_retry_delay(3), 4)  # 1 * 2^2 = 4
        self.assertEqual(get_retry_delay(4), 8)  # 1 * 2^3 = 8

    def test_custom_base(self):
        """测试自定义基础值"""
        self.assertEqual(get_retry_delay(1, base=2), 2)  # 2 * 2^0 = 2
        self.assertEqual(get_retry_delay(2, base=2), 4)  # 2 * 2^1 = 4
        self.assertEqual(get_retry_delay(3, base=2), 8)  # 2 * 2^2 = 8

    def test_cap_functionality(self):
        """测试最大延迟上限功能"""
        self.assertEqual(get_retry_delay(1, cap=5), 1)
        self.assertEqual(get_retry_delay(2, cap=5), 2)
        self.assertEqual(get_retry_delay(3, cap=5), 4)
        self.assertEqual(get_retry_delay(4, cap=5), 5)  # 被上限限制

if __name__ == '__main__':
    unittest.main()
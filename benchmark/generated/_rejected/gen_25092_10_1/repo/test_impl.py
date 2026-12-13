import unittest
from impl import get_retry_delay

class TestRetryDelay(unittest.TestCase):
    def test_basic_exponential(self):
        """测试基本的指数退避计算"""
        self.assertEqual(get_retry_delay(0, base=1, cap=100), 1)
        self.assertEqual(get_retry_delay(1, base=1, cap=100), 2)
        self.assertEqual(get_retry_delay(2, base=1, cap=100), 4)

    def test_custom_base(self):
        """测试自定义基数"""
        self.assertEqual(get_retry_delay(0, base=2, cap=100), 2)
        self.assertEqual(get_retry_delay(1, base=2, cap=100), 4)

    def test_cap_applied(self):
        """测试上限被正确应用"""
        self.assertEqual(get_retry_delay(5, base=1, cap=10), 10)
        self.assertEqual(get_retry_delay(10, base=1, cap=5), 5)

if __name__ == '__main__':
    unittest.main()
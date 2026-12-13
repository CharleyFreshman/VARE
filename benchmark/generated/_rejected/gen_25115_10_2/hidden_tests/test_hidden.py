import unittest
from impl import get_retry_delay

class TestHidden(unittest.TestCase):
    def test_cap_at_first_attempt(self):
        """测试在第一次尝试时应用上限"""
        self.assertEqual(get_retry_delay(2, base=2, cap=5), 3)

    def test_cap_with_large_base(self):
        """测试大基础值下的上限应用"""
        self.assertEqual(get_retry_delay(1, base=10, cap=5), 5)

    def test_no_cap_large_attempt(self):
        """测试不应用上限时的大指数计算"""
        self.assertEqual(get_retry_delay(10), 512)

    def test_cap_equals_value(self):
        """测试延迟恰好等于上限时的值"""
        self.assertEqual(get_retry_delay(3, base=2, cap=4), 4)

    def test_zero_attempt(self):
        """测试零次尝试的行为"""
        self.assertEqual(get_retry_delay(0), 0.5)

import unittest
from impl import get_retry_delay

class TestHidden(unittest.TestCase):
    def test_cap_at_first_attempt(self):
        """测试在首次重试时也正确应用上限"""
        self.assertEqual(get_retry_delay(2, base=2, cap=5), 3)

    def test_cap_equals_base(self):
        """测试当 cap 等于 base 时的行为"""
        self.assertEqual(get_retry_delay(0, base=5, cap=5), 5)

    def test_zero_attempt(self):
        """测试 attempt 为 0 时的行为"""
        self.assertEqual(get_retry_delay(0, base=3, cap=10), 3)

    def test_large_attempt_with_small_cap(self):
        """测试大尝试次数但小上限的情况"""
        self.assertEqual(get_retry_delay(20, base=1, cap=7), 7)

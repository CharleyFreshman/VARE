import unittest
from impl import retry_backoff_time

class TestHiddenRetryBackoff(unittest.TestCase):
    def test_zero_attempt_with_base(self):
        """即使指定基数，attempt=0 也应该返回 0"""
        self.assertEqual(retry_backoff_time(0, base=5), 0)

    def test_large_attempt(self):
        """大attempt值应该正确计算"""
        self.assertEqual(retry_backoff_time(5), 32)

    def test_base_one(self):
        """基数为1时，所有attempt都应该返回0或1"""
        self.assertEqual(retry_backoff_time(0, base=1), 0)
        self.assertEqual(retry_backoff_time(1, base=1), 1)
        self.assertEqual(retry_backoff_time(5, base=1), 1)

    def test_negative_attempt(self):
        """负数的attempt应该返回0（边界情况）"""
        self.assertEqual(retry_backoff_time(-1), 0)
        self.assertEqual(retry_backoff_time(-5, base=2), 0)

if __name__ == '__main__':
    unittest.main()
import unittest
from impl import retry_backoff_time

class TestRetryBackoff(unittest.TestCase):
    def test_first_attempt_no_backoff(self):
        """首次重试（attempt=0）应该没有退避"""
        self.assertEqual(retry_backoff_time(0), 0)

    def test_second_attempt(self):
        """第二次重试（attempt=1）应该退避 base 时间"""
        self.assertEqual(retry_backoff_time(1), 2)

    def test_third_attempt(self):
        """第三次重试（attempt=2）应该退避 base^2 时间"""
        self.assertEqual(retry_backoff_time(2), 4)

    def test_custom_base(self):
        """自定义基数应该正常工作"""
        self.assertEqual(retry_backoff_time(1, base=3), 3)
        self.assertEqual(retry_backoff_time(2, base=3), 9)

if __name__ == '__main__':
    unittest.main()
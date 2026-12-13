import unittest
from unittest.mock import patch
import impl

class TestRetryWithBackoff(unittest.TestCase):
    @patch('time.sleep')
    def test_zero_initial_delay(self, mock_sleep):
        """测试初始延迟为0时的退避行为"""
        call_count = [0]
        def failing_func():
            call_count[0] += 1
            if call_count[0] < 3:
                raise ValueError("Temporary error")
            return "success"
        
        result = impl.retry_with_backoff(failing_func, max_retries=3, initial_delay=0)
        self.assertEqual(result, "success")
        # 应该有2次重试延迟调用，延迟时间为0, 0, 0
        self.assertEqual(mock_sleep.call_count, 2)
        
    @patch('time.sleep')
    def test_max_retries_zero(self, mock_sleep):
        """测试最大重试次数为0时应返回默认值"""
        def always_failing():
            raise ValueError("Always fails")
        
        result = impl.retry_with_backoff(always_failing, max_retries=0, default="default_value")
        self.assertEqual(result, "default_value")
        self.assertEqual(mock_sleep.call_count, 0)

if __name__ == '__main__':
    unittest.main()
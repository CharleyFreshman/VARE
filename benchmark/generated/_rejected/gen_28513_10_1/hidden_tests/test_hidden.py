import unittest
from unittest.mock import patch
import impl

class TestHiddenRetryCases(unittest.TestCase):
    @patch('time.sleep')
    def test_exponential_backoff_timing(self, mock_sleep):
        """测试指数退避的时间计算是否正确"""
        call_count = [0]
        def failing_func():
            call_count[0] += 1
            if call_count[0] < 4:
                raise ValueError("Temporary error")
            return "success"
        
        result = impl.retry_with_backoff(failing_func, max_retries=5, initial_delay=1.0)
        self.assertEqual(result, "success")
        # 检查延迟时间：1.0, 2.0, 4.0
        expected_delays = [1.0, 2.0, 4.0]
        actual_delays = [call[1][0] for call in mock_sleep.call_args_list]
        self.assertEqual(actual_delays, expected_delays)
    
    @patch('time.sleep')
    def test_max_retries_one(self, mock_sleep):
        """测试最大重试次数为1时的行为"""
        call_count = [0]
        def failing_func():
            call_count[0] += 1
            if call_count[0] < 2:
                raise ValueError("Temporary error")
            return "success"
        
        result = impl.retry_with_backoff(failing_func, max_retries=1, initial_delay=1.0)
        self.assertEqual(result, "success")
        self.assertEqual(mock_sleep.call_count, 0)
    
    @patch('time.sleep')
    def test_all_attempts_fail(self, mock_sleep):
        """测试所有重试都失败时返回默认值"""
        def always_failing():
            raise ValueError("Always fails")
        
        result = impl.retry_with_backoff(always_failing, max_retries=3, initial_delay=1.0, default="default")
        self.assertEqual(result, "default")
        self.assertEqual(mock_sleep.call_count, 3)

if __name__ == '__main__':
    unittest.main()
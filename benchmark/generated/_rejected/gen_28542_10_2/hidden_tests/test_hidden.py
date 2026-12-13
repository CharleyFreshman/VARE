import unittest
from impl import retry_with_backoff

class TestHiddenRetryCases(unittest.TestCase):
    def test_max_retries_one(self):
        """最大重试次数为1时只尝试一次"""
        call_count = [0]
        def always_fail():
            call_count[0] += 1
            raise Exception("fail")
        result = retry_with_backoff(always_fail, max_retries=1)
        self.assertEqual(result, 'failed')
        self.assertEqual(call_count[0], 1)

    def test_exponential_backoff_timing(self):
        """指数退避的时间间隔正确"""
        import time
        delays = []
        original_sleep = time.sleep
        def mock_sleep(delay):
            delays.append(delay)
        time.sleep = mock_sleep
        
        call_count = [0]
        def always_fail():
            call_count[0] += 1
            raise Exception("fail")
        
        try:
            result = retry_with_backoff(always_fail, max_retries=3, base_delay=1.0)
        finally:
            time.sleep = original_sleep
        
        self.assertEqual(result, 'failed')
        self.assertEqual(len(delays), 2)  # 3次尝试，2次延迟
        self.assertAlmostEqual(delays[0], 1.0, places=5)
        self.assertAlmostEqual(delays[1], 2.0, places=5)

    def test_success_on_last_attempt(self):
        """在最后一次尝试时成功"""
        call_count = [0]
        def succeed_on_third():
            call_count[0] += 1
            if call_count[0] < 3:
                raise Exception("fail")
        result = retry_with_backoff(succeed_on_third, max_retries=3)
        self.assertEqual(result, 'success')
        self.assertEqual(call_count[0], 3)

    def test_zero_max_retries(self):
        """最大重试次数为0时不重试"""
        call_count = [0]
        def always_fail():
            call_count[0] += 1
            raise Exception("fail")
        result = retry_with_backoff(always_fail, max_retries=0)
        self.assertEqual(result, 'failed')
        self.assertEqual(call_count[0], 0)

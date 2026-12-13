import unittest
from impl import retry_with_backoff

class TestRetryBackoff(unittest.TestCase):
    def test_success_on_first_try(self):
        """首次就成功"""
        call_count = [0]
        def succeed():
            call_count[0] += 1
            if call_count[0] < 2:
                raise ValueError("fail")
        result = retry_with_backoff(succeed, max_retries=3)
        self.assertEqual(result, 'success')
        self.assertEqual(call_count[0], 2)

    def test_success_after_failures(self):
        """在多次失败后成功"""
        call_count = [0]
        def eventually_succeed():
            call_count[0] += 1
            if call_count[0] < 3:
                raise RuntimeError("fail")
        result = retry_with_backoff(eventually_succeed, max_retries=5)
        self.assertEqual(result, 'success')
        self.assertEqual(call_count[0], 3)

    def test_all_failures(self):
        """所有尝试都失败"""
        call_count = [0]
        def always_fail():
            call_count[0] += 1
            raise Exception("always fail")
        result = retry_with_backoff(always_fail, max_retries=3)
        self.assertEqual(result, 'failed')
        self.assertEqual(call_count[0], 3)

if __name__ == '__main__':
    unittest.main()
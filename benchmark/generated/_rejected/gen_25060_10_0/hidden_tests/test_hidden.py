import unittest
from impl import get_retry_delay

class TestHidden(unittest.TestCase):
    def test_base_3_sequence(self):
        # 测试不同基数
        self.assertEqual(get_retry_delay(0, base=3), 0)
        self.assertEqual(get_retry_delay(1, base=3), 1)
        self.assertEqual(get_retry_delay(2, base=3), 3)
    
    def test_cap_at_first_attempt(self):
        # 当 cap 小于计算值时
        self.assertEqual(get_retry_delay(0, base=2, cap=5), 0)
        self.assertEqual(get_retry_delay(1, base=2, cap=5), 1)
        self.assertEqual(get_retry_delay(2, base=2, cap=5), 3)
    
    def test_negative_attempt(self):
        # 负数的尝试次数应该返回 0
        self.assertEqual(get_retry_delay(-1, base=2), 0)
    
    def test_large_attempt_with_cap(self):
        # 大数值尝试次数但被 cap 限制
        self.assertEqual(get_retry_delay(100, base=2, cap=1000), 1000)

if __name__ == '__main__':
    unittest.main()
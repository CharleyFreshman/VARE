import unittest
from impl import get_retry_delay

class TestGetRetryDelay(unittest.TestCase):
    def test_first_retry_delay(self):
        # 第一次重试（attempt=0）应该返回 0
        self.assertEqual(get_retry_delay(0, base=2), 0)
    
    def test_second_retry_delay(self):
        # 第二次重试（attempt=1）应该返回 1
        self.assertEqual(get_retry_delay(1, base=2), 1)
    
    def test_third_retry_delay(self):
        # 第三次重试（attempt=2）应该返回 2
        self.assertEqual(get_retry_delay(2, base=2), 2)
    
    def test_cap_functionality(self):
        # 测试最大延迟上限
        self.assertEqual(get_retry_delay(5, base=2, cap=10), 10)

if __name__ == '__main__':
    unittest.main()
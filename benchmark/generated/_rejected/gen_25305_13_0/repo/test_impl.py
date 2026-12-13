import unittest
from impl import RateLimiter

class TestRateLimiter(unittest.TestCase):
    def test_basic_allow(self):
        limiter = RateLimiter(rate=1, capacity=5)
        self.assertTrue(limiter.is_allowed(0))
        self.assertTrue(limiter.is_allowed(1))
        self.assertTrue(limiter.is_allowed(2))

if __name__ == '__main__':
    unittest.main()
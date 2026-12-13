import unittest
from impl import RateLimiter

class TestHidden(unittest.TestCase):
    def test_threshold_exact(self):
        limiter = RateLimiter(rate=1, capacity=3)
        for i in range(3):
            self.assertTrue(limiter.is_allowed(i))
        self.assertFalse(limiter.is_allowed(3))

    def test_refill_and_reuse(self):
        limiter = RateLimiter(rate=1, capacity=2)
        self.assertTrue(limiter.is_allowed(0))
        self.assertTrue(limiter.is_allowed(1))
        self.assertFalse(limiter.is_allowed(2))
        self.assertTrue(limiter.is_allowed(3))

    def test_capacity_exceeded_after_refill(self):
        limiter = RateLimiter(rate=2, capacity=3)
        for i in range(3):
            limiter.is_allowed(i)
        self.assertFalse(limiter.is_allowed(10))

if __name__ == '__main__':
    unittest.main()
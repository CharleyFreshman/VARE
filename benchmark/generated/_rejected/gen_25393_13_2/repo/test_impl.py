import unittest
from impl import TokenBucket

class TestTokenBucket(unittest.TestCase):
    def test_capacity_limit(self):
        bucket = TokenBucket(capacity=5, refill_rate=1)
        self.assertTrue(bucket.is_allowed(1))
        self.assertTrue(bucket.is_allowed(1))
        self.assertTrue(bucket.is_allowed(1))
        self.assertTrue(bucket.is_allowed(1))
        self.assertTrue(bucket.is_allowed(1))
        self.assertFalse(bucket.is_allowed(1))

if __name__ == '__main__':
    unittest.main()
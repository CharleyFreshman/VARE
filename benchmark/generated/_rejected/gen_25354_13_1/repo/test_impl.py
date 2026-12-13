import unittest
from impl import TokenBucket

class TestTokenBucket(unittest.TestCase):
    def test_basic_allowance(self):
        bucket = TokenBucket(5, 1)
        self.assertTrue(bucket.is_allowed(1))
        self.assertTrue(bucket.is_allowed(1))
        self.assertFalse(bucket.is_allowed(5))

    def test_capacity_limit(self):
        bucket = TokenBucket(3, 0.5)
        self.assertTrue(bucket.is_allowed(1))
        self.assertTrue(bucket.is_allowed(1))
        self.assertTrue(bucket.is_allowed(1))
        self.assertFalse(bucket.is_allowed(1))

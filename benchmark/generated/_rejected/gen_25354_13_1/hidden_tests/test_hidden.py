import unittest
from impl import TokenBucket

class TestHidden(unittest.TestCase):
    def test_threshold_exact(self):
        bucket = TokenBucket(2, 1)
        self.assertTrue(bucket.is_allowed(1))
        self.assertTrue(bucket.is_allowed(1))
        self.assertFalse(bucket.is_allowed(1))

    def test_refill_and_reuse(self):
        bucket = TokenBucket(2, 1)
        self.assertTrue(bucket.is_allowed(1))
        bucket.refill(1)
        self.assertTrue(bucket.is_allowed(1))

    def test_capacity_exceeded_after_refill(self):
        bucket = TokenBucket(2, 1)
        bucket.refill(5)
        self.assertTrue(bucket.is_allowed(1))
        self.assertTrue(bucket.is_allowed(1))
        self.assertFalse(bucket.is_allowed(1))

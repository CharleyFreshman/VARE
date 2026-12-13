import unittest
from impl import TokenBucket

class TestTokenBucketHidden(unittest.TestCase):
    def test_refill_over_capacity(self):
        bucket = TokenBucket(capacity=3, refill_rate=10)
        bucket.tokens = 1
        bucket.last_refill = 0
        bucket._refill(100)
        self.assertEqual(bucket.tokens, 3)

    def test_zero_cost_allowed(self):
        bucket = TokenBucket(capacity=1, refill_rate=1)
        bucket.tokens = 0
        self.assertTrue(bucket.is_allowed(0))

    def test_negative_cost_rejected(self):
        bucket = TokenBucket(capacity=5, refill_rate=1)
        bucket.tokens = 5
        self.assertFalse(bucket.is_allowed(-1))

    def test_refill_preserves_capacity(self):
        bucket = TokenBucket(capacity=2, refill_rate=100)
        bucket.tokens = 0
        bucket.last_refill = 0
        bucket._refill(1000)
        self.assertEqual(bucket.tokens, 2)

    def test_multiple_refills(self):
        bucket = TokenBucket(capacity=10, refill_rate=2)
        bucket.tokens = 5
        bucket.last_refill = 0
        bucket._refill(100)
        self.assertEqual(bucket.tokens, 10)
        bucket._refill(50)
        self.assertEqual(bucket.tokens, 10)

    def test_cost_exceeds_capacity(self):
        bucket = TokenBucket(capacity=3, refill_rate=1)
        self.assertFalse(bucket.is_allowed(5))

    def test_refill_with_zero_rate(self):
        bucket = TokenBucket(capacity=5, refill_rate=0)
        bucket.tokens = 3
        bucket.last_refill = 0
        bucket._refill(100)
        self.assertEqual(bucket.tokens, 3)

    def test_initial_state(self):
        bucket = TokenBucket(capacity=7, refill_rate=3)
        self.assertEqual(bucket.tokens, 7)
        self.assertEqual(bucket.capacity, 7)
        self.assertEqual(bucket.refill_rate, 3)

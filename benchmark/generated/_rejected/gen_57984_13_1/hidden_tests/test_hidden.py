import time
from impl import TokenBucket

def test_refill_behavior():
    bucket = TokenBucket(capacity=10, refill_rate=5)
    bucket.get_tokens(5, now=1)
    # 1 秒后，应该有 5 个 token 补充
    assert bucket.get_tokens(5, now=2) == 5
    assert bucket.tokens == 0

def test_capacity_limit():
    bucket = TokenBucket(capacity=10, refill_rate=5)
    # 快速获取 token，不应该超过 capacity
    assert bucket.get_tokens(10, now=1) == 10
    assert bucket.get_tokens(10, now=1) == 0

def test_zero_requested():
    bucket = TokenBucket(capacity=10, refill_rate=5)
    assert bucket.get_tokens(0, now=1) == 0

def test_refill_over_capacity():
    bucket = TokenBucket(capacity=10, refill_rate=5)
    bucket.get_tokens(5, now=1)
    # 3 秒后，理论上会补充 15 个，但被 capacity 限制
    assert bucket.get_tokens(10, now=4) == 5

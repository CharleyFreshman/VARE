import pytest
from impl import TokenBucket


def test_refill_and_partial_consume():
    bucket = TokenBucket(rate=5, capacity=10)
    # 消耗一些令牌
    bucket.get_tokens(5, now=0)
    assert bucket.tokens == 5
    # 等待一段时间，令牌会补充
    bucket.get_tokens(3, now=2)
    # 2 秒 * 5 = 10 个新令牌，但上一次只剩 5，补充后应该是 min(10, 5+10) = 10
    assert bucket.tokens == 10


def test_capacity_limit():
    bucket = TokenBucket(rate=10, capacity=5)
    # 即使经过很长时间，令牌数也不能超过 capacity
    bucket.get_tokens(1, now=0)
    bucket.get_tokens(1, now=100)
    assert bucket.tokens <= 5


def test_zero_requested():
    bucket = TokenBucket(rate=1, capacity=10)
    result = bucket.get_tokens(0, now=1)
    assert result == 0
    assert bucket.tokens == 10


def test_requested_exceeds_capacity():
    bucket = TokenBucket(rate=1, capacity=5)
    result = bucket.get_tokens(10, now=1)
    assert result == 5
    assert bucket.tokens == 0
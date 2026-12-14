import pytest
from impl import TokenBucket


def test_basic_rate_limiting():
    bucket = TokenBucket(rate=1, capacity=10)
    # 初始状态下有 10 个令牌
    assert bucket.tokens == 10
    # 请求 10 个令牌，应该成功返回 10
    result = bucket.get_tokens(10, now=1)
    assert result == 10
    # 此时令牌数应该为 0
    assert bucket.tokens == 0
    # 再请求 10 个令牌，当前只有 0 个，应该返回 0
    result = bucket.get_tokens(10, now=2)
    assert result == 0
    assert bucket.tokens == 0
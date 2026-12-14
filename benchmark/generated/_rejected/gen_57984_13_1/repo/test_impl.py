import time
from impl import TokenBucket

def test_basic_rate_limiting():
    bucket = TokenBucket(capacity=10, refill_rate=5)
    # 初始状态下获取 5 个 token
    assert bucket.get_tokens(5, now=1) == 5
    # 再获取 10 个 token，超过剩余的 5 个
    assert bucket.get_tokens(10, now=2) == 0
    # 检查剩余 token 数
    assert bucket.tokens == 0

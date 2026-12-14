import time
from impl import TokenBucket

def test_basic_rate_limiting():
    bucket = TokenBucket(rate=10, capacity=100)
    assert bucket.get_tokens(5) == 5
    assert bucket.get_tokens(5) == 5
    assert bucket.get_tokens(5) == 5
    assert bucket.get_tokens(5) == 5
    assert bucket.get_tokens(5) == 5
    assert bucket.get_tokens(5) == 5
    assert bucket.get_tokens(5) == 5
    assert bucket.get_tokens(5) == 5
    assert bucket.get_tokens(5) == 5
    assert bucket.get_tokens(5) == 5
    assert bucket.get_tokens(5) == 0

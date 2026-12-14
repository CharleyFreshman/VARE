import time
from impl import TokenBucket

def test_time_based_refill():
    bucket = TokenBucket(rate=10, capacity=100)
    bucket.get_tokens(100)
    time.sleep(0.15)
    assert bucket.get_tokens(2) == 2
    assert bucket.get_tokens(1) == 1

def test_capacity_limit():
    bucket = TokenBucket(rate=100, capacity=10)
    time.sleep(0.2)
    assert bucket.get_tokens(10) == 10
    assert bucket.get_tokens(10) == 0

def test_rapid_calls():
    bucket = TokenBucket(rate=100, capacity=100)
    for _ in range(50):
        assert bucket.get_tokens(1) == 1

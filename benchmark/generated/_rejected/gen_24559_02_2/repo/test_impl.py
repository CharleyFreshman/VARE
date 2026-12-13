import time
from impl import Cache

def test_lru_with_ttl_expiration():
    cache = Cache(capacity=3, ttl=1)
    cache.put(1, 100)
    cache.put(2, 200)
    cache.put(3, 300)
    time.sleep(1.1)
    result = cache.get(1)
    assert result == -1, f"Expected -1 for expired key, got {result}"
    assert 1 not in cache._data, "Expired key should be removed from cache"

def test_lru_order_after_access():
    cache = Cache(capacity=3)
    cache.put(1, 100)
    cache.put(2, 200)
    cache.put(3, 300)
    cache.get(1)
    cache.get(2)
    keys = list(cache._data.keys())
    assert keys == [3, 1, 2], f"Expected [3, 1, 2], got {keys}"

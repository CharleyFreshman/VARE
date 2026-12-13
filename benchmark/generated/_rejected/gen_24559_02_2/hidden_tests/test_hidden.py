import time
from impl import Cache

def test_ttl_not_expired():
    cache = Cache(capacity=3, ttl=2)
    cache.put(1, 100)
    time.sleep(0.5)
    result = cache.get(1)
    assert result == 100, f"Expected 100 for valid key, got {result}"

def test_multiple_expirations():
    cache = Cache(capacity=5, ttl=1)
    for i in range(5):
        cache.put(i, i * 10)
    time.sleep(1.1)
    for i in range(5):
        result = cache.get(i)
        assert result == -1, f"Key {i} should be expired"

def test_capacity_eviction_with_ttl():
    cache = Cache(capacity=3, ttl=5)
    cache.put(1, 100)
    cache.put(2, 200)
    cache.put(3, 300)
    cache.put(4, 400)
    assert 1 not in cache._data, "LRU key should be evicted"

def test_update_existing_key():
    cache = Cache(capacity=3, ttl=2)
    cache.put(1, 100)
    time.sleep(0.5)
    cache.put(1, 150)
    time.sleep(0.5)
    result = cache.get(1)
    assert result == 150, f"Expected 150 after update, got {result}"

def test_zero_ttl_never_expires():
    cache = Cache(capacity=3, ttl=0)
    cache.put(1, 100)
    time.sleep(0.5)
    result = cache.get(1)
    assert result == 100, f"Expected 100 with ttl=0, got {result}"

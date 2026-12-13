import time
from impl import Cache

def test_ttl_expiry_removes_from_lru():
    cache = Cache(3, 1)
    cache.put(1, 100)
    cache.put(2, 200)
    time.sleep(1.5)
    cache.get(1)
    assert 1 not in cache.cache
    assert 2 in cache.cache

def test_access_order_after_expiry():
    cache = Cache(3, 1)
    cache.put(1, 100)
    cache.put(2, 200)
    time.sleep(1.5)
    cache.get(1)
    cache.put(3, 300)
    cache.put(4, 400)
    assert cache.get(2) == 200
    assert cache.get(3) == 300
    assert cache.get(4) == 400

def test_expired_items_cleaned_before_eviction():
    cache = Cache(2, 1)
    cache.put(1, 100)
    time.sleep(1.5)
    cache.put(2, 200)
    cache.put(3, 300)
    assert cache.get(1) == -1
    assert cache.get(2) == 200
    assert cache.get(3) == 300

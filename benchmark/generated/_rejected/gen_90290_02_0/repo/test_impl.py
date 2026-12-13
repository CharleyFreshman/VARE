import time
from impl import Cache

def test_basic_put_get():
    cache = Cache(3, 10)
    cache.put(1, 100)
    cache.put(2, 200)
    cache.put(3, 300)
    assert cache.get(1) == 100
    assert cache.get(2) == 200
    assert cache.get(3) == 300

def test_lru_eviction():
    cache = Cache(2, 100)
    cache.put(1, 100)
    cache.put(2, 200)
    cache.put(3, 300)
    assert cache.get(1) == -1
    assert cache.get(2) == 200
    assert cache.get(3) == 300

def test_ttl_expiry():
    cache = Cache(3, 1)
    cache.put(1, 100)
    time.sleep(1.5)
    assert cache.get(1) == -1
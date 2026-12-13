import time
from impl import Cache

def test_ttl_not_expired():
    cache = Cache(3, 5)
    cache.put(1, 100)
    time.sleep(2)
    assert cache.get(1) == 100

def test_multiple_access_updates_lru():
    cache = Cache(2, 100)
    cache.put(1, 100)
    cache.put(2, 200)
    cache.get(1)
    cache.put(3, 300)
    assert cache.get(1) == 100
    assert cache.get(2) == -1

def test_update_existing_key():
    cache = Cache(2, 100)
    cache.put(1, 100)
    cache.put(1, 150)
    assert cache.get(1) == 150

def test_ttl_expiry_removes_from_lru():
    cache = Cache(3, 1)
    cache.put(1, 100)
    cache.put(2, 200)
    time.sleep(1.5)
    cache.get(1)
    cache.put(3, 300)
    cache.put(4, 400)
    assert cache.get(2) == 200

def test_access_order_after_expiry():
    cache = Cache(3, 1)
    cache.put(1, 100)
    cache.put(2, 200)
    time.sleep(1.5)
    cache.get(1)
    cache.put(3, 300)
    assert cache.get(2) == 200

def test_zero_ttl():
    cache = Cache(3, 0)
    cache.put(1, 100)
    time.sleep(0.1)
    assert cache.get(1) == -1
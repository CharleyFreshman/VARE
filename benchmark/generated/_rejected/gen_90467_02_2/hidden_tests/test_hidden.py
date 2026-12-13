import time
from impl import Cache

def test_ttl_expiry():
    cache = Cache(3, 1)
    cache.put(1, 100)
    cache.put(2, 200)
    time.sleep(1.5)
    assert cache.get(1) == -1
    assert cache.get(2) == -1

def test_access_order_after_expiry():
    cache = Cache(3, 1)
    cache.put(1, 100)
    cache.put(2, 200)
    cache.put(3, 300)
    time.sleep(1.5)
    assert cache.get(2) == 200
    cache.put(4, 400)
    assert cache.get(1) == -1
    assert cache.get(3) == 300
    assert cache.get(4) == 400

def test_update_existing_key():
    cache = Cache(2, 10)
    cache.put(1, 100)
    cache.put(2, 200)
    cache.put(1, 150)
    cache.put(3, 300)
    assert cache.get(1) == 150
    assert cache.get(2) == -1
    assert cache.get(3) == 300
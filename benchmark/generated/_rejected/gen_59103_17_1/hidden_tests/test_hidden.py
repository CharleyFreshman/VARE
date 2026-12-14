import time
import pytest
from impl import Cache

def test_multiple_expired_keys():
    cache = Cache(5, ttl=1)
    for i in range(3):
        cache.put(i, i * 10)
    time.sleep(1.1)
    for i in range(3):
        assert cache.get(i) is None

def test_expired_key_removed_from_cache():
    cache = Cache(3, ttl=1)
    cache.put(1, 100)
    cache.put(2, 200)
    time.sleep(1.1)
    cache.get(1)
    assert 1 not in cache.data, "Expired key should be removed"

def test_ttl_zero_no_expiration():
    cache = Cache(3, ttl=0)
    cache.put(1, 100)
    time.sleep(0.5)
    assert cache.get(1) == 100

def test_evict_expired_count():
    cache = Cache(5, ttl=1)
    for i in range(3):
        cache.put(i, i * 10)
    time.sleep(1.1)
    count = cache.evict_expired()
    assert count == 3
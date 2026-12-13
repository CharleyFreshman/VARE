import time
import pytest
from impl import Cache


def test_basic_put_get():
    cache = Cache()
    cache.put('a', 1)
    assert cache.get('a') == 1


def test_lru_eviction():
    cache = Cache(capacity=2)
    cache.put('a', 1)
    cache.put('b', 2)
    cache.put('c', 3)
    assert cache.get('a') is None
    assert cache.get('b') == 2
    assert cache.get('c') == 3


def test_ttl_expiry():
    cache = Cache(ttl=0.1)
    cache.put('key', 42)
    assert cache.get('key') == 42
    time.sleep(0.15)
    assert cache.get('key') is None

import time
from impl import Cache

def test_multiple_ttl_entries():
    cache = Cache()
    cache.set('a', 1, ttl_seconds=0.1)
    cache.set('b', 2, ttl_seconds=0.1)
    cache.set('c', 3, ttl_seconds=0.1)
    time.sleep(0.15)
    assert cache.get('a') is None
    assert cache.get('b') is None
    assert cache.get('c') is None

def test_ttl_delete_on_expiry():
    cache = Cache()
    cache.set('x', 100, ttl_seconds=0.1)
    time.sleep(0.15)
    cache.get('x')
    assert 'x' not in cache.ttl, 'TTL entry should be removed after expiry'

def test_ttl_with_lru_eviction():
    cache = Cache(max_size=2)
    cache.set('a', 1, ttl_seconds=0.1)
    cache.set('b', 2)
    cache.set('c', 3)
    time.sleep(0.15)
    assert cache.get('a') is None
    assert cache.get('b') == 2
    assert cache.get('c') == 3

def test_no_ttl_returns_immediately():
    cache = Cache()
    cache.set('key', 'value')
    assert cache.get('key') == 'value'

def test_ttl_refresh_on_access():
    cache = Cache()
    cache.set('refresh', 1, ttl_seconds=0.2)
    time.sleep(0.1)
    cache.get('refresh')
    time.sleep(0.15)
    assert cache.get('refresh') == 1
import time
from impl import Cache

def test_ttl_not_expired():
    cache = Cache(ttl_seconds=5)
    cache.set('x', 200)
    time.sleep(0.5)
    result = cache.get('x')
    assert result == 200, f'Expected 200, got {result}'

def test_ttl_multiple_keys():
    cache = Cache(ttl_seconds=1)
    cache.set('k1', 1)
    cache.set('k2', 2)
    time.sleep(1.5)
    assert cache.get('k1') is None
    assert cache.get('k2') is None

def test_ttl_refresh_on_access():
    cache = Cache(ttl_seconds=2)
    cache.set('key', 'value')
    time.sleep(1)
    cache.get('key')
    time.sleep(1.5)
    result = cache.get('key')
    assert result == 'value', 'Access should refresh TTL'

def test_delete_after_expiration():
    cache = Cache(ttl_seconds=1)
    cache.set('del', 1)
    time.sleep(1.5)
    cache.delete('del')
    assert 'del' not in cache._data
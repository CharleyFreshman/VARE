import time
from impl import TTLCache

def test_delete_removes_key():
    cache = TTLCache(ttl=10)
    cache.set(1, 'value')
    cache.delete(1)
    assert cache.get(1) is None

def test_get_nonexistent_key():
    cache = TTLCache(ttl=10)
    assert cache.get(999) is None

def test_multiple_keys_independent():
    cache = TTLCache(ttl=10)
    cache.set('a', 1)
    cache.set('b', 2)
    cache.set('c', 3)
    assert cache.get('a') == 1
    assert cache.get('b') == 2
    assert cache.get('c') == 3

def test_ttl_boundary_exactly_expired():
    cache = TTLCache(ttl=0.5)
    cache.set(1, 'test')
    time.sleep(0.5)
    result = cache.get(1)
    assert result is None

def test_ttl_just_before_expired():
    cache = TTLCache(ttl=1)
    cache.set(1, 'test')
    time.sleep(0.9)
    result = cache.get(1)
    assert result == 'test'
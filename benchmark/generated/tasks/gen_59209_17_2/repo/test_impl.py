import time
from impl import TTLCache

def test_ttl_valid_key_returns_value():
    cache = TTLCache(ttl=10)
    cache.set(1, 'hello')
    result = cache.get(1)
    assert result == 'hello'

def test_ttl_expired_key_returns_none():
    cache = TTLCache(ttl=0.1)
    cache.set(1, 'world')
    time.sleep(0.2)
    result = cache.get(1)
    assert result is None
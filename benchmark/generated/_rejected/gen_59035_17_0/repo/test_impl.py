import time
from impl import Cache

def test_ttl_expiration():
    cache = Cache(ttl_seconds=1)
    cache.set('a', 100)
    time.sleep(1.5)
    result = cache.get('a')
    assert result is None, f'Expected None for expired key, got {result}'
    assert 'a' not in cache._data, 'Expired key should be removed from cache'
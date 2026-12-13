import time
import pytest
from impl import Cache

def test_ttl_expiration():
    cache = Cache()
    cache.set('a', 1, ttl_seconds=0.1)
    time.sleep(0.15)
    result = cache.get('a')
    assert result is None, f"Expected None for expired key, got {result}"

def test_ttl_not_expired():
    cache = Cache()
    cache.set('b', 2, ttl_seconds=1)
    result = cache.get('b')
    assert result == 2, f"Expected 2 for valid key, got {result}"
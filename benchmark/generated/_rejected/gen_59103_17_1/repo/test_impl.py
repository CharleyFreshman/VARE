import time
import pytest
from impl import Cache

def test_ttl_expired_key_returns_none():
    cache = Cache(3, ttl=1)
    cache.put(1, 100)
    time.sleep(1.1)
    result = cache.get(1)
    assert result is None, f"Expected None for expired key, got {result}"

def test_ttl_valid_key_returns_value():
    cache = Cache(3, ttl=5)
    cache.put(1, 100)
    result = cache.get(1)
    assert result == 100, f"Expected 100, got {result}"
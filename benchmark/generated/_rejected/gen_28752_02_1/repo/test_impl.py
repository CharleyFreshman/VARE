import time
import pytest
from impl import Cache


def test_ttl_basic_expiry():
    cache = Cache(ttl_seconds=1)
    cache.put('key1', 1)
    assert cache.get('key1') == 1
    time.sleep(1.5)
    assert cache.get('key1') is None


def test_ttl_refresh_on_access():
    cache = Cache(ttl_seconds=1)
    cache.put('refresh', 1)
    time.sleep(0.5)
    assert cache.get('refresh') == 1
    time.sleep(0.6)
    assert cache.get('refresh') == 1
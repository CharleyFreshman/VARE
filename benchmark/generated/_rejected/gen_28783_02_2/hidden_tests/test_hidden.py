import time
import pytest
from impl import Cache


def test_ttl_no_refresh_on_miss():
    cache = Cache(ttl=0.1)
    cache.put('exists', 1)
    time.sleep(0.15)
    cache.get('exists')
    assert cache.get('exists') == 1


def test_ttl_no_refresh_on_hit():
    cache = Cache(ttl=0.5)
    cache.put('key', 100)
    time.sleep(0.1)
    assert cache.get('key') == 100
    time.sleep(0.3)
    assert cache.get('key') == 100


def test_access_time_not_refreshed_on_expired_key():
    cache = Cache(ttl=0.1)
    cache.put('key', 1)
    time.sleep(0.15)
    cache.get('key')
    assert cache.access_times.get('key') is None


def test_nonexistent_key_no_refresh():
    cache = Cache()
    cache.put('a', 1)
    cache.get('b')
    assert cache.access_times.get('b') is None
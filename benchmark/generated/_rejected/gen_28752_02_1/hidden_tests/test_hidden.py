import time
import pytest
from impl import Cache


def test_ttl_refresh_on_access():
    cache = Cache(ttl_seconds=1)
    cache.put('refresh', 1)
    time.sleep(0.5)
    assert cache.get('refresh') == 1
    time.sleep(0.6)
    assert cache.get('refresh') == 1


def test_ttl_multiple_access_refresh():
    cache = Cache(ttl_seconds=1)
    cache.put('multi', 1)
    time.sleep(0.3)
    assert cache.get('multi') == 1
    time.sleep(0.4)
    assert cache.get('multi') == 1
    time.sleep(0.4)
    assert cache.get('multi') == 1


def test_ttl_no_refresh_on_miss():
    cache = Cache(ttl_seconds=1)
    cache.put('exists', 1)
    time.sleep(0.5)
    assert cache.get('nonexistent') is None
    time.sleep(0.6)
    assert cache.get('exists') == 1


def test_ttl_delete_clears_expiry():
    cache = Cache(ttl_seconds=1)
    cache.put('del', 1)
    cache.delete('del')
    time.sleep(0.5)
    assert cache.get('del') is None
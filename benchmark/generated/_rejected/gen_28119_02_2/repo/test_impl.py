import pytest
from impl import LRUCache


def test_basic_put_get():
    cache = LRUCache(2)
    cache.put(1, 'a')
    cache.put(2, 'b')
    assert cache.get(1) == 'a'
    assert cache.get(2) == 'b'


def test_cache_capacity_limit():
    cache = LRUCache(2)
    cache.put(1, 'a')
    cache.put(2, 'b')
    cache.put(3, 'c')
    assert cache.size() == 2
    assert cache.get(1) == -1
    assert cache.get(2) == 'b'
    assert cache.get(3) == 'c'


def test_lru_eviction_order():
    cache = LRUCache(2)
    cache.put(1, 'a')
    cache.put(2, 'b')
    cache.get(1)
    cache.put(3, 'c')
    assert cache.get(2) == -1
    assert cache.get(1) == 'a'
    assert cache.get(3) == 'c'
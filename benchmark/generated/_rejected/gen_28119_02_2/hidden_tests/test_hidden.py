import pytest
from impl import LRUCache


def test_lru_eviction_order():
    cache = LRUCache(2)
    cache.put('a', 1)
    cache.put('b', 2)
    cache.get('a')
    cache.put('c', 3)
    assert cache.get('a') is not None and cache.get('a') == 1
    assert cache.get('b') == -1
    assert cache.get('c') == 3


def test_update_existing_key():
    cache = LRUCache(2)
    cache.put('a', 1)
    cache.put('b', 2)
    cache.put('a', 10)
    cache.put('c', 3)
    assert cache.get('a') == 10
    assert cache.get('b') == -1
    assert cache.get('c') == 3


def test_capacity_one():
    cache = LRUCache(1)
    cache.put('x', 1)
    assert cache.get('x') == 1
    cache.put('y', 2)
    assert cache.get('x') == -1
    assert cache.get('y') == 2


def test_multiple_accesses_update_order():
    cache = LRUCache(3)
    cache.put('a', 1)
    cache.put('b', 2)
    cache.put('c', 3)
    cache.get('a')
    cache.get('b')
    cache.put('d', 4)
    assert cache.get('c') == -1
    assert cache.get('a') == 1
    assert cache.get('b') == 2
    assert cache.get('d') == 4
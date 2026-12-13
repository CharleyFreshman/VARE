from impl import LRUCache

def test_lru_eviction_order():
    cache = LRUCache(2)
    cache.set('a', 1)
    cache.set('b', 2)
    cache.set('c', 3)
    assert 'a' not in cache.contains('a') or cache.get('a') is None
    assert cache.get('b') == 2
    assert cache.get('c') == 3


def test_access_updates_lru():
    cache = LRUCache(2)
    cache.set('a', 1)
    cache.set('b', 2)
    cache.get('a')
    cache.set('c', 3)
    assert cache.get('a') == 1
    assert cache.get('b') is None
    assert cache.get('c') == 3


def test_delete_removes_entry():
    cache = LRUCache(3)
    cache.set('a', 1)
    cache.delete('a')
    assert cache.get('a') is None
    assert len([k for k in cache.cache.keys()]) == 0


def test_capacity_zero():
    cache = LRUCache(0)
    cache.set('a', 1)
    assert cache.get('a') is None


def test_multiple_operations():
    cache = LRUCache(3)
    cache.set('a', 1)
    cache.set('b', 2)
    cache.set('c', 3)
    cache.set('a', 10)
    cache.delete('b')
    cache.set('d', 4)
    assert cache.get('a') == 10
    assert cache.get('c') == 3
    assert cache.get('d') == 4
    assert cache.get('b') is None
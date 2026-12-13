from impl import Cache

def test_lru_eviction_order():
    cache = Cache(2)
    cache.put('a', 1)
    cache.put('b', 2)
    cache.put('c', 3)  # 'a' should be evicted
    assert cache.get('a') == -1, 'a should be evicted'
    assert cache.get('b') == 2, 'b should exist'
    assert cache.get('c') == 3, 'c should exist'

def test_access_updates_lru():
    cache = Cache(2)
    cache.put('a', 1)
    cache.put('b', 2)
    cache.get('a')  # access 'a', making 'b' the LRU
    cache.put('c', 3)  # 'b' should be evicted
    assert cache.get('a') == 1, 'a should still exist'
    assert cache.get('b') == -1, 'b should be evicted'
    assert cache.get('c') == 3, 'c should exist'

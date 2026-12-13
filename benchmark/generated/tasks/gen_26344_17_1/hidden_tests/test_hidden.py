from impl import Cache

def test_lru_no_evict_when_full_and_accessed():
    cache = Cache(2)
    cache.put('a', 1)
    cache.put('b', 2)
    cache.get('a')  # access 'a', making 'b' the LRU
    cache.put('c', 3)  # 'b' should be evicted, 'a' should remain
    assert cache.get('a') == 1, 'a should still exist'
    assert cache.get('b') == -1, 'b should be evicted'
    assert cache.get('c') == 3, 'c should exist'

def test_lru_update_existing_key():
    cache = Cache(2)
    cache.put('a', 1)
    cache.put('b', 2)
    cache.put('a', 10)  # update 'a', should not evict anything
    assert cache.get('a') == 10, 'a should have new value'
    assert cache.get('b') == 2, 'b should still exist'

def test_lru_single_capacity():
    cache = Cache(1)
    cache.put('a', 1)
    cache.put('b', 2)  # 'a' should be evicted
    assert cache.get('a') == -1, 'a should be evicted'
    assert cache.get('b') == 2, 'b should exist'

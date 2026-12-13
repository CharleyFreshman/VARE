from impl import Cache

def test_lru_multiple_access():
    cache = Cache(3)
    cache.put('x', 10)
    cache.put('y', 20)
    cache.put('z', 30)
    cache.get('x')
    cache.get('z')
    cache.put('w', 40)
    assert cache.get('y') == -1, 'y should be evicted'
    assert cache.get('x') == 10, 'x should still exist'
    assert cache.get('z') == 30, 'z should still exist'

def test_lru_access_after_put():
    cache = Cache(2)
    cache.put('a', 1)
    cache.put('b', 2)
    cache.get('a')
    cache.put('c', 3)
    assert cache.get('b') == -1, 'b should be evicted'
    assert cache.get('a') == 1, 'a should still exist'

def test_lru_single_capacity():
    cache = Cache(1)
    cache.put('k', 100)
    cache.get('k')
    cache.put('n', 200)
    assert cache.get('k') == -1, 'k should be evicted'
    assert cache.get('n') == 200, 'n should exist'

def test_lru_no_evict_when_full_and_accessed():
    cache = Cache(2)
    cache.put('a', 1)
    cache.put('b', 2)
    cache.get('a')
    cache.get('b')
    cache.put('c', 3)
    assert cache.get('a') == 1, 'a should still exist'
    assert cache.get('b') == 2, 'b should still exist'
    assert cache.get('c') == 3, 'c should exist'
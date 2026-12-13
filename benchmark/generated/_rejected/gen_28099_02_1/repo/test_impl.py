from impl import LRUCache

def test_capacity_one_same_key():
    cache = LRUCache(1)
    cache.set('a', 1)
    cache.set('a', 2)
    assert cache.get('a') == 2


def test_get_nonexistent_key():
    cache = LRUCache(2)
    result = cache.get('nonexistent')
    assert result is None


def test_delete_nonexistent_key():
    cache = LRUCache(2)
    cache.delete('nonexistent')
    assert cache.get('nonexistent') is None
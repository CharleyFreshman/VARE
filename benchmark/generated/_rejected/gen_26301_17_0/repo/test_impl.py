from impl import Cache

def test_lru_eviction_order():
    cache = Cache(3)
    cache.put('a', 1)
    cache.put('b', 2)
    cache.put('c', 3)
    # 访问 'a'，应将其移到最近使用位置
    assert cache.get('a') == 1
    # 此时 'b' 是最旧的，'a' 已成为最近使用
    # 再插入新键，应淘汰 'b' 而不是 'a'
    cache.put('d', 4)
    assert cache.get('b') == -1, 'b should be evicted'
    assert cache.get('a') == 1, 'a should still exist'
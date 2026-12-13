import time
from impl import Cache

def test_lru_eviction():
    cache = Cache(2)
    cache.put('a', 1)
    cache.put('b', 2)
    cache.get('a')  # 访问 'a'，应提升为最近使用
    cache.put('c', 3)  # 容量满，应淘汰 'b' 而非 'a'
    assert cache.get('a') == 1, 'a 应该未被淘汰'
    assert cache.get('b') is None, 'b 应该被淘汰'
    assert cache.get('c') == 3, 'c 应该在缓存中'

def test_ttl_expiry():
    cache = Cache(2, ttl=0.1)
    cache.put('x', 100)
    time.sleep(0.15)
    assert cache.get('x') is None, '过期条目应返回 None'

def test_size_tracking():
    cache = Cache(3)
    assert cache.size() == 0
    cache.put('a', 1)
    cache.put('b', 2)
    cache.put('c', 3)
    assert cache.size() == 3
    cache.put('d', 4)  # 触发淘汰
    assert cache.size() == 3
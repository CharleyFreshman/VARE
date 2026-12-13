import time
from impl import Cache

def test_lru_order_after_multiple_access():
    cache = Cache(3)
    cache.put('a', 1)
    cache.put('b', 2)
    cache.put('c', 3)
    cache.get('a')
    cache.get('b')
    cache.put('d', 4)  # 应淘汰 'c'
    assert cache.get('a') == 1
    assert cache.get('b') == 2
    assert cache.get('c') is None
    assert cache.get('d') == 4

def test_ttl_renewal_on_access():
    cache = Cache(2, ttl=0.2)
    cache.put('k', 1)
    time.sleep(0.1)
    cache.get('k')  # 访问后续时间戳应更新
    time.sleep(0.15)
    assert cache.get('k') == 1, '访问后 TTL 应续期'

def test_update_existing_key_size():
    cache = Cache(2)
    cache.put('a', 1)
    cache.put('a', 2)  # 更新不应增加 size
    assert cache.size() == 1

def test_evict_expired_before_new():
    cache = Cache(2, ttl=0.1)
    cache.put('a', 1)
    time.sleep(0.15)
    cache.get('a')  # 触发过期删除
    cache.put('b', 2)
    cache.put('c', 3)
    assert cache.size() == 2
    assert cache.get('b') == 2
    assert cache.get('c') == 3
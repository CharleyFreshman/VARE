import time
from impl import TTLCache

def test_ttl_not_expired():
    cache = TTLCache(ttl=5)
    cache.set('x', 100)
    time.sleep(0.5)
    assert cache.get('x') == 100, '未过期键应返回正确值'

def test_ttl_boundary():
    cache = TTLCache(ttl=2)
    cache.set('b', 1)
    time.sleep(1.9)
    assert cache.get('b') == 1, '刚好未过期'
    time.sleep(0.2)
    assert cache.get('b') is None, '已过期'

def test_ttl_delete_after_expire():
    cache = TTLCache(ttl=1)
    cache.set('c', 2)
    time.sleep(1.1)
    cache.get('c')  # 触发删除
    assert 'c' not in cache._timestamps, '过期键时间戳应被删除'

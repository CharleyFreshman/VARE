import time
from impl import TTLCache

def test_ttl_expire():
    cache = TTLCache(ttl=1)
    cache.set('a', 1)
    time.sleep(1.1)
    assert cache.get('a') is None, '过期键应返回 None'
    assert 'a' not in cache._data, '过期键应被删除'

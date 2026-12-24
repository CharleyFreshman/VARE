from cache import Cache
from service import analyse


def compute(rows):
    return sum(rows)


def test_tenant_isolation():
    cache = Cache(ttl=60)
    assert analyse(cache, "t-a", "ds-1", "v1", [1, 2], 0.0, compute) == 3
    assert analyse(cache, "t-b", "ds-1", "v1", [10], 0.0, compute) == 10


def test_datasource_isolation():
    cache = Cache(ttl=60)
    assert analyse(cache, "t-a", "ds-1", "v1", [1], 0.0, compute) == 1
    assert analyse(cache, "t-a", "ds-2", "v1", [5], 0.0, compute) == 5


def test_ttl_boundary_and_expiry():
    cache = Cache(ttl=30)
    analyse(cache, "t-a", "ds-1", "v1", [1], 0.0, compute)
    assert cache.get("t-a", "ds-1", "v1", 30.0) == 1
    assert cache.get("t-a", "ds-1", "v1", 30.1) is None


def test_zero_value_is_a_cache_hit_not_a_miss():
    cache = Cache(ttl=60)
    calls = {"n": 0}

    def zero(rows):
        calls["n"] += 1
        return 0

    assert analyse(cache, "t-a", "ds-1", "v1", [], 0.0, zero) == 0
    assert analyse(cache, "t-a", "ds-1", "v1", [], 5.0, zero) == 0
    assert calls["n"] == 1


def test_put_overwrites_same_scope():
    cache = Cache(ttl=60)
    cache.put("t-a", "ds-1", "v1", "old", 0.0)
    cache.put("t-a", "ds-1", "v1", "new", 1.0)
    assert cache.get("t-a", "ds-1", "v1", 2.0) == "new"

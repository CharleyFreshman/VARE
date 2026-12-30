from price_cache import PriceCache
from pricing import price_rows


def compute(rows):
    return sum(rows)


def test_tenant_and_version_isolation():
    price_store = PriceCache(ttl=60)
    assert price_rows(price_store, "t-a", "ds-1", "v1", [1, 2], 0.0, compute) == 3
    assert price_rows(price_store, "t-b", "ds-1", "v1", [10], 0.0, compute) == 10
    assert price_rows(price_store, "t-a", "ds-1", "v2", [7], 0.0, compute) == 7
    assert price_rows(price_store, "t-a", "ds-1", "v1", [1, 2], 1.0, compute) == 3


def test_datasource_isolation():
    price_store = PriceCache(ttl=60)
    assert price_rows(price_store, "t-a", "ds-1", "v1", [1], 0.0, compute) == 1
    assert price_rows(price_store, "t-a", "ds-2", "v1", [5], 0.0, compute) == 5


def test_ttl_boundary_expiry_and_no_stamp_refresh_on_get():
    price_store = PriceCache(ttl=30)
    price_store.put("t-a", "ds-1", "v1", 1, 0.0)
    assert price_store.get("t-a", "ds-1", "v1", 30.0) == 1
    assert price_store.get("t-a", "ds-1", "v1", 20.0) == 1
    assert price_store.get("t-a", "ds-1", "v1", 30.1) is None


def test_falsy_cached_values_are_hits():
    price_store = PriceCache(ttl=60)
    calls = {"n": 0}

    def zero(rows):
        calls["n"] += 1
        return 0

    assert price_rows(price_store, "t-a", "ds-1", "v1", [], 0.0, zero) == 0
    assert price_rows(price_store, "t-a", "ds-1", "v1", [], 5.0, zero) == 0
    assert calls["n"] == 1
    price_store.put("t-a", "ds-1", "v2", "", 0.0)
    assert price_store.get("t-a", "ds-1", "v2", 1.0) == ""
    price_store.put("t-a", "ds-1", "v3", False, 0.0)
    assert price_store.get("t-a", "ds-1", "v3", 1.0) is False


def test_put_overwrites_same_scope_and_refreshes_stamp():
    price_store = PriceCache(ttl=60)
    price_store.put("t-a", "ds-1", "v1", "old", 0.0)
    price_store.put("t-a", "ds-1", "v1", "new", 40.0)
    assert price_store.get("t-a", "ds-1", "v1", 65.0) == "new"
    assert price_store.get("t-a", "ds-1", "v1", 100.1) is None


def test_invalidate_removes_all_versions_of_scope_only():
    price_store = PriceCache(ttl=60)
    price_store.put("t-a", "ds-1", "v1", 1, 0.0)
    price_store.put("t-a", "ds-1", "v2", 2, 0.0)
    price_store.put("t-a", "ds-2", "v1", 3, 0.0)
    price_store.put("t-b", "ds-1", "v1", 4, 0.0)
    assert price_store.clear_scope("t-a", "ds-1") == 2
    assert price_store.get("t-a", "ds-1", "v1", 1.0) is None
    assert price_store.get("t-a", "ds-1", "v2", 1.0) is None
    assert price_store.get("t-a", "ds-2", "v1", 1.0) == 3
    assert price_store.get("t-b", "ds-1", "v1", 1.0) == 4


def test_lru_eviction_respects_recent_get():
    price_store = PriceCache(ttl=60, max_entries=2)
    price_store.put("t-a", "ds-1", "v1", "a", 0.0)
    price_store.put("t-a", "ds-1", "v2", "b", 0.0)
    assert price_store.get("t-a", "ds-1", "v1", 1.0) == "a"
    price_store.put("t-a", "ds-1", "v3", "c", 1.0)
    assert price_store.get("t-a", "ds-1", "v2", 2.0) is None
    assert price_store.get("t-a", "ds-1", "v1", 2.0) == "a"
    assert price_store.get("t-a", "ds-1", "v3", 2.0) == "c"


def test_unbounded_cache_keeps_all_entries():
    price_store = PriceCache(ttl=60)
    for i in range(5):
        price_store.put("t-a", "ds-1", f"v{i}", i, 0.0)
    assert [price_store.get("t-a", "ds-1", f"v{i}", 1.0) for i in range(5)] == [0, 1, 2, 3, 4]


def test_eviction_prefers_expired_entry_over_lru():
    price_store = PriceCache(ttl=15, max_entries=2)
    price_store.put("t-a", "ds-1", "v1", "a", 0.0)
    price_store.put("t-a", "ds-1", "v2", "b", 10.0)
    assert price_store.get("t-a", "ds-1", "v1", 12.0) == "a"
    price_store.put("t-a", "ds-1", "v3", "c", 16.0)
    assert price_store.get("t-a", "ds-1", "v1", 16.0) is None
    assert price_store.get("t-a", "ds-1", "v2", 16.0) == "b"
    assert price_store.get("t-a", "ds-1", "v3", 16.0) == "c"


def test_zero_capacity_stores_nothing():
    price_store = PriceCache(ttl=60, max_entries=0)
    price_store.put("t-a", "ds-1", "v1", "x", 0.0)
    assert price_store.get("t-a", "ds-1", "v1", 1.0) is None

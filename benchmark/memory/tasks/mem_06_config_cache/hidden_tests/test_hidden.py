from config_loader import load
from snapcache import SnapshotCache


def test_namespace_env_and_revision_are_isolated():
    cache = SnapshotCache(ttl=60)
    cache.put("app", "prod", "r1", "A", 0.0)
    cache.put("other", "prod", "r1", "B", 0.0)
    cache.put("app", "dev", "r1", "C", 0.0)
    cache.put("app", "prod", "r2", "D", 0.0)
    assert cache.get("app", "prod", "r1", 1.0) == "A"
    assert cache.get("other", "prod", "r1", 1.0) == "B"
    assert cache.get("app", "dev", "r1", 1.0) == "C"
    assert cache.get("app", "prod", "r2", 1.0) == "D"


def test_ttl_boundary_expiry_and_no_stamp_refresh_on_get():
    cache = SnapshotCache(ttl=30)
    cache.put("app", "prod", "r1", 1, 0.0)
    assert cache.get("app", "prod", "r1", 30.0) == 1
    assert cache.get("app", "prod", "r1", 20.0) == 1
    assert cache.get("app", "prod", "r1", 30.1) is None


def test_falsy_cached_values_are_hits_not_reparsed():
    cache = SnapshotCache(ttl=30)
    calls = {"n": 0}

    def zero(rows):
        calls["n"] += 1
        return 0

    assert load(cache, "app", "prod", "r1", [], 0.0, zero) == 0
    assert load(cache, "app", "prod", "r1", [], 5.0, zero) == 0
    assert calls["n"] == 1
    cache.put("app", "prod", "r2", "", 0.0)
    assert cache.get("app", "prod", "r2", 1.0) == ""
    cache.put("app", "prod", "r3", False, 0.0)
    assert cache.get("app", "prod", "r3", 1.0) is False


def test_put_overwrites_same_scope_and_refreshes_stamp():
    cache = SnapshotCache(ttl=30)
    cache.put("app", "prod", "r1", "old", 0.0)
    cache.put("app", "prod", "r1", "new", 20.0)
    assert cache.get("app", "prod", "r1", 45.0) == "new"
    assert cache.get("app", "prod", "r1", 50.1) is None


def test_drop_removes_all_revisions_of_scope_only():
    cache = SnapshotCache(ttl=60)
    cache.put("app", "prod", "r1", 1, 0.0)
    cache.put("app", "prod", "r2", 2, 0.0)
    cache.put("app", "dev", "r1", 3, 0.0)
    cache.put("other", "prod", "r1", 4, 0.0)
    assert cache.drop("app", "prod") == 2
    assert cache.get("app", "prod", "r1", 1.0) is None
    assert cache.get("app", "prod", "r2", 1.0) is None
    assert cache.get("app", "dev", "r1", 1.0) == 3
    assert cache.get("other", "prod", "r1", 1.0) == 4


def test_lru_eviction_respects_recent_get():
    cache = SnapshotCache(ttl=60, max_entries=2)
    cache.put("app", "prod", "r1", "a", 0.0)
    cache.put("app", "prod", "r2", "b", 0.0)
    assert cache.get("app", "prod", "r1", 1.0) == "a"
    cache.put("app", "prod", "r3", "c", 1.0)
    assert cache.get("app", "prod", "r2", 2.0) is None
    assert cache.get("app", "prod", "r1", 2.0) == "a"
    assert cache.get("app", "prod", "r3", 2.0) == "c"


def test_unbounded_cache_keeps_all_entries():
    cache = SnapshotCache(ttl=60)
    for i in range(5):
        cache.put("app", "prod", f"r{i}", i, 0.0)
    assert [cache.get("app", "prod", f"r{i}", 1.0) for i in range(5)] == [0, 1, 2, 3, 4]

from profile_loader import load_profile
from profile_snap import ProfileCache


def test_namespace_env_and_revision_are_isolated():
    profile_store = ProfileCache(ttl=60)
    profile_store.put("app", "prod", "r1", "A", 0.0)
    profile_store.put("other", "prod", "r1", "B", 0.0)
    profile_store.put("app", "dev", "r1", "C", 0.0)
    profile_store.put("app", "prod", "r2", "D", 0.0)
    assert profile_store.get("app", "prod", "r1", 1.0) == "A"
    assert profile_store.get("other", "prod", "r1", 1.0) == "B"
    assert profile_store.get("app", "dev", "r1", 1.0) == "C"
    assert profile_store.get("app", "prod", "r2", 1.0) == "D"


def test_ttl_boundary_expiry_and_no_stamp_refresh_on_get():
    profile_store = ProfileCache(ttl=30)
    profile_store.put("app", "prod", "r1", 1, 0.0)
    assert profile_store.get("app", "prod", "r1", 30.0) == 1
    assert profile_store.get("app", "prod", "r1", 20.0) == 1
    assert profile_store.get("app", "prod", "r1", 30.1) is None


def test_falsy_cached_values_are_hits_not_reparsed():
    profile_store = ProfileCache(ttl=30)
    calls = {"n": 0}

    def zero(rows):
        calls["n"] += 1
        return 0

    assert load_profile(profile_store, "app", "prod", "r1", [], 0.0, zero) == 0
    assert load_profile(profile_store, "app", "prod", "r1", [], 5.0, zero) == 0
    assert calls["n"] == 1
    profile_store.put("app", "prod", "r2", "", 0.0)
    assert profile_store.get("app", "prod", "r2", 1.0) == ""
    profile_store.put("app", "prod", "r3", False, 0.0)
    assert profile_store.get("app", "prod", "r3", 1.0) is False


def test_put_overwrites_same_scope_and_refreshes_stamp():
    profile_store = ProfileCache(ttl=30)
    profile_store.put("app", "prod", "r1", "old", 0.0)
    profile_store.put("app", "prod", "r1", "new", 20.0)
    assert profile_store.get("app", "prod", "r1", 45.0) == "new"
    assert profile_store.get("app", "prod", "r1", 50.1) is None


def test_drop_removes_all_revisions_of_scope_only():
    profile_store = ProfileCache(ttl=60)
    profile_store.put("app", "prod", "r1", 1, 0.0)
    profile_store.put("app", "prod", "r2", 2, 0.0)
    profile_store.put("app", "dev", "r1", 3, 0.0)
    profile_store.put("other", "prod", "r1", 4, 0.0)
    assert profile_store.remove_scope("app", "prod") == 2
    assert profile_store.get("app", "prod", "r1", 1.0) is None
    assert profile_store.get("app", "prod", "r2", 1.0) is None
    assert profile_store.get("app", "dev", "r1", 1.0) == 3
    assert profile_store.get("other", "prod", "r1", 1.0) == 4


def test_lru_eviction_respects_recent_get():
    profile_store = ProfileCache(ttl=60, max_entries=2)
    profile_store.put("app", "prod", "r1", "a", 0.0)
    profile_store.put("app", "prod", "r2", "b", 0.0)
    assert profile_store.get("app", "prod", "r1", 1.0) == "a"
    profile_store.put("app", "prod", "r3", "c", 1.0)
    assert profile_store.get("app", "prod", "r2", 2.0) is None
    assert profile_store.get("app", "prod", "r1", 2.0) == "a"
    assert profile_store.get("app", "prod", "r3", 2.0) == "c"


def test_unbounded_cache_keeps_all_entries():
    profile_store = ProfileCache(ttl=60)
    for i in range(5):
        profile_store.put("app", "prod", f"r{i}", i, 0.0)
    assert [profile_store.get("app", "prod", f"r{i}", 1.0) for i in range(5)] == [0, 1, 2, 3, 4]

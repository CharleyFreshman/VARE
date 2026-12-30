from profile_loader import load_profile
from profile_snap import ProfileCache


def counting_parse():
    calls = {"n": 0}

    def parse(rows):
        calls["n"] += 1
        return {"rows": len(rows), "call": calls["n"]}

    return parse


def test_same_scope_hits_cache():
    profile_store = ProfileCache(ttl=30)
    parse = counting_parse()
    first = load_profile(profile_store, "app", "prod", "r1", [1, 2], 0.0, parse)
    second = load_profile(profile_store, "app", "prod", "r1", [1, 2], 10.0, parse)
    assert first == second and first["call"] == 1


def test_new_revision_misses_cache():
    profile_store = ProfileCache(ttl=30)
    parse = counting_parse()
    load_profile(profile_store, "app", "prod", "r1", [1], 0.0, parse)
    fresh = load_profile(profile_store, "app", "prod", "r2", [1, 2, 3], 1.0, parse)
    assert fresh["call"] == 2 and fresh["rows"] == 3

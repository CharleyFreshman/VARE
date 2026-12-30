from release_loader import hydrate
from release_snap import ReleaseCache


def counting_parse():
    calls = {"n": 0}

    def parse(rows):
        calls["n"] += 1
        return {"rows": len(rows), "call": calls["n"]}

    return parse


def test_same_scope_hits_cache():
    release_cache = ReleaseCache(ttl=30)
    parse = counting_parse()
    first = hydrate(release_cache, "app", "prod", "r1", [1, 2], 0.0, parse)
    second = hydrate(release_cache, "app", "prod", "r1", [1, 2], 10.0, parse)
    assert first == second and first["call"] == 1


def test_new_revision_misses_cache():
    release_cache = ReleaseCache(ttl=30)
    parse = counting_parse()
    hydrate(release_cache, "app", "prod", "r1", [1], 0.0, parse)
    fresh = hydrate(release_cache, "app", "prod", "r2", [1, 2, 3], 1.0, parse)
    assert fresh["call"] == 2 and fresh["rows"] == 3

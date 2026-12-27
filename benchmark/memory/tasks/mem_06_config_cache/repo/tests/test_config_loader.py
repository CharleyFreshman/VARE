from config_loader import load
from snapcache import SnapshotCache


def counting_parse():
    calls = {"n": 0}

    def parse(rows):
        calls["n"] += 1
        return {"rows": len(rows), "call": calls["n"]}

    return parse


def test_same_scope_hits_cache():
    cache = SnapshotCache(ttl=30)
    parse = counting_parse()
    first = load(cache, "app", "prod", "r1", [1, 2], 0.0, parse)
    second = load(cache, "app", "prod", "r1", [1, 2], 10.0, parse)
    assert first == second and first["call"] == 1


def test_new_revision_misses_cache():
    cache = SnapshotCache(ttl=30)
    parse = counting_parse()
    load(cache, "app", "prod", "r1", [1], 0.0, parse)
    fresh = load(cache, "app", "prod", "r2", [1, 2, 3], 1.0, parse)
    assert fresh["call"] == 2 and fresh["rows"] == 3

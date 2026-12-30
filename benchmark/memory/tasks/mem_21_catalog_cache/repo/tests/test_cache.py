from catalog_cache import CatalogCache
from catalog_service import summarize_catalog


def counting_compute():
    calls = {"n": 0}

    def compute(rows):
        calls["n"] += 1
        return {"rows": len(rows), "call": calls["n"]}

    return compute


def test_same_scope_hits_cache():
    catalog_store = CatalogCache(ttl=60)
    compute = counting_compute()
    first = summarize_catalog(catalog_store, "t-a", "ds-1", "v1", [1, 2], 0.0, compute)
    second = summarize_catalog(catalog_store, "t-a", "ds-1", "v1", [1, 2], 10.0, compute)
    assert first == second and first["call"] == 1


def test_new_version_misses_cache():
    catalog_store = CatalogCache(ttl=60)
    compute = counting_compute()
    summarize_catalog(catalog_store, "t-a", "ds-1", "v1", [1], 0.0, compute)
    fresh = summarize_catalog(catalog_store, "t-a", "ds-1", "v2", [1, 2, 3], 1.0, compute)
    assert fresh["call"] == 2 and fresh["rows"] == 3

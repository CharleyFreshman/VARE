from cache import Cache


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


def test_ttl_expires_and_removes():
    clock = FakeClock()
    cache = Cache(clock=clock)
    cache.set("k", "v", ttl=10)
    clock.now = 9.9
    assert cache.get("k") == "v"
    clock.now = 10
    assert cache.get("k") is None
    assert cache.size() == 0


def test_no_ttl_never_expires():
    clock = FakeClock()
    cache = Cache(clock=clock)
    cache.set("k", "v")
    clock.now = 10_000
    assert cache.get("k") == "v"


def test_nested_key_normalized():
    cache = Cache()
    cache.set({"a": [1, 2]}, "n")
    assert cache.get({"a": (1, 2)}) == "n"


def test_distinct_keys_not_merged():
    cache = Cache()
    cache.set({"a": 1}, "x")
    cache.set({"a": 2}, "y")
    assert cache.get({"a": 1}) == "x"
    assert cache.get({"a": 2}) == "y"


def test_service_reuses_cache():
    calls = []

    class CountingCache(Cache):
        def get(self, key):
            calls.append(key)
            return super().get(key)

    from service import UserService

    service = UserService()
    service.cache = CountingCache()
    service.display_name({"id": 7, "name": "bob"})
    service.display_name({"id": 7, "name": "bob"})
    assert len(calls) == 2
    assert service.cache.size() == 1

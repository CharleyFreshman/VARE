from cache import Cache
from service import UserService


def test_hit_and_miss():
    cache = Cache()
    cache.set("a", 1)
    assert cache.get("a") == 1
    assert cache.get("b") is None


def test_dict_key_order_insensitive():
    cache = Cache()
    cache.set({"x": 1, "y": 2}, "v")
    assert cache.get({"y": 2, "x": 1}) == "v"


def test_service_normalizes_name():
    service = UserService()
    assert service.display_name({"id": 1, "name": "  alice "}) == "Alice"

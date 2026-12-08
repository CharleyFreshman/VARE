from cache import Cache

DEFAULT_TTL = 30


class UserService:
    def __init__(self, clock=None):
        self.cache = Cache() if clock is None else Cache(clock=clock)

    def display_name(self, user):
        key = {"id": user["id"]}
        cached = self.cache.get(key)
        if cached is not None:
            return cached
        name = (user["name"] or "").strip().title()
        self.cache.set(key, name, ttl=DEFAULT_TTL)
        return name

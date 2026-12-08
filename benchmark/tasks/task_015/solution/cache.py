import time


def _key(key):
    if isinstance(key, dict):
        return tuple(sorted((k, _key(v)) for k, v in key.items()))
    if isinstance(key, (list, tuple)):
        return tuple(_key(v) for v in key)
    if isinstance(key, set):
        return frozenset(_key(v) for v in key)
    return key


class Cache:
    def __init__(self, clock=time.monotonic):
        self._clock = clock
        self._data = {}

    def get(self, key):
        norm = _key(key)
        entry = self._data.get(norm)
        if entry is None:
            return None
        expires, value = entry
        if expires is not None and self._clock() >= expires:
            del self._data[norm]
            return None
        return value

    def set(self, key, value, ttl=None):
        expires = None if not ttl else self._clock() + ttl
        self._data[_key(key)] = (expires, value)

    def size(self):
        return len(self._data)

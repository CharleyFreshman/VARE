import time


class Cache:
    def __init__(self, clock=time.monotonic):
        self._clock = clock
        self._data = {}

    def get(self, key):
        return self._data.get(key)

    def set(self, key, value, ttl=None):
        self._data[key] = value

    def size(self):
        return len(self._data)

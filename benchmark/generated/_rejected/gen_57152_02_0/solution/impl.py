import time

class TTLCache:
    def __init__(self, ttl: int):
        self.ttl = ttl
        self._data = {}
        self._timestamps = {}

    def set(self, key, value):
        self._data[key] = value
        self._timestamps[key] = time.time()

    def get(self, key):
        if key not in self._data:
            return None
        if time.time() - self._timestamps[key] > self.ttl:
            del self._data[key]
            del self._timestamps[key]
            return None
        return self._data[key]

    def delete(self, key):
        if key in self._data:
            del self._data[key]
        if key in self._timestamps:
            del self._timestamps[key]

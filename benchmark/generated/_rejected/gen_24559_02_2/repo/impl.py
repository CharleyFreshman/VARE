import time
from collections import OrderedDict

class Cache:
    def __init__(self, capacity: int, ttl: int = 0):
        self.capacity = capacity
        self.ttl = ttl
        self._data = OrderedDict()
        self._timestamps = {}

    def put(self, key: int, value: int) -> None:
        if key in self._data:
            del self._data[key]
        elif len(self._data) >= self.capacity:
            oldest_key = next(iter(self._data))
            del self._data[oldest_key]
            del self._timestamps[oldest_key]
        self._data[key] = value
        self._timestamps[key] = time.time()

    def get(self, key: int) -> int:
        if key not in self._data:
            return -1
        if self.ttl > 0:
            if time.time() - self._timestamps[key] > self.ttl:
                del self._data[key]
                del self._timestamps[key]
                return -1
        self._data.move_to_end(key)
        return self._data[key]

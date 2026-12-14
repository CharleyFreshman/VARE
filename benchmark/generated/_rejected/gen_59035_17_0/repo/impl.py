import time

class Cache:
    def __init__(self, ttl_seconds=60):
        self.ttl = ttl_seconds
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
        self._timestamps[key] = time.time()
        return self._data[key]
    
    def delete(self, key):
        self._data.pop(key, None)
        self._timestamps.pop(key, None)
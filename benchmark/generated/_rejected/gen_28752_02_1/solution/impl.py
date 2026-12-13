import time
from collections import OrderedDict

class Cache:
    def __init__(self, ttl_seconds=60):
        self.ttl = ttl_seconds
        self._data = OrderedDict()
        self._expires = {}
    
    def put(self, key, value):
        self._data[key] = value
        self._expires[key] = time.time() + self.ttl
        if key in self._data:
            self._data.move_to_end(key)
    
    def get(self, key):
        if key not in self._data:
            return None
        if time.time() > self._expires[key]:
            del self._data[key]
            del self._expires[key]
            return None
        self._expires[key] = time.time() + self.ttl
        return self._data[key]
    
    def delete(self, key):
        if key in self._data:
            del self._data[key]
        if key in self._expires:
            del self._expires[key]
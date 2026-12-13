import time
from collections import OrderedDict

class Cache:
    def __init__(self, max_size=100):
        self.max_size = max_size
        self.cache = OrderedDict()
        self.ttl = {}
    
    def get(self, key):
        if key not in self.cache:
            return None
        if key in self.ttl and time.time() > self.ttl[key]:
            del self.cache[key]
            del self.ttl[key]
            return None
        value = self.cache.pop(key)
        self.cache[key] = value
        return value
    
    def set(self, key, value, ttl_seconds=None):
        if key in self.cache:
            del self.cache[key]
        self.cache[key] = value
        if ttl_seconds:
            self.ttl[key] = time.time() + ttl_seconds
    
    def delete(self, key):
        if key in self.cache:
            del self.cache[key]
        if key in self.ttl:
            del self.ttl[key]
import time

class Cache:
    def __init__(self, capacity: int, ttl: int):
        self.capacity = capacity
        self.ttl = ttl
        self.cache = {}
        self.lru = []
        self.creation_time = {}
    
    def _is_expired(self, key: int) -> bool:
        if key not in self.creation_time:
            return False
        return time.time() - self.creation_time[key] > self.ttl
    
    def _remove_expired(self) -> None:
        expired_keys = [k for k in self.cache if self._is_expired(k)]
        for k in expired_keys:
            del self.cache[k]
            del self.creation_time[k]
            if k in self.lru:
                self.lru.remove(k)
    
    def put(self, key: int, value: int) -> None:
        self._remove_expired()
        if key in self.cache:
            self.lru.remove(key)
            self.lru.append(key)
            self.cache[key] = value
            self.creation_time[key] = time.time()
        else:
            if len(self.cache) >= self.capacity:
                oldest = self.lru.pop(0)
                del self.cache[oldest]
                del self.creation_time[oldest]
            self.cache[key] = value
            self.lru.append(key)
            self.creation_time[key] = time.time()
    
    def get(self, key: int) -> int:
        if key not in self.cache:
            return -1
        if self._is_expired(key):
            del self.cache[key]
            del self.creation_time[key]
            self.lru.remove(key)
            return -1
        self.lru.remove(key)
        self.lru.append(key)
        return self.cache[key]
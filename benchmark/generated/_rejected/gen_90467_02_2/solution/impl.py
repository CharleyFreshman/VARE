import time

class Cache:
    def __init__(self, capacity: int, ttl: int):
        self.capacity = capacity
        self.ttl = ttl
        self.cache = {}
        self.order = []
    
    def put(self, key: int, value: int) -> None:
        if key in self.cache:
            self.cache[key] = (value, time.time() + self.ttl)
            self.order.remove(key)
            self.order.append(key)
        else:
            if len(self.cache) >= self.capacity:
                oldest = self.order.pop(0)
                del self.cache[oldest]
            self.cache[key] = (value, time.time() + self.ttl)
            self.order.append(key)
    
    def get(self, key: int) -> int:
        if key not in self.cache:
            return -1
        value, expiry = self.cache[key]
        if time.time() > expiry:
            del self.cache[key]
            self.order.remove(key)
            return -1
        self.order.remove(key)
        self.order.append(key)
        return value
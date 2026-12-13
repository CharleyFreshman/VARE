import time

class Cache:
    def __init__(self, capacity: int, ttl: int):
        self.capacity = capacity
        self.ttl = ttl
        self.cache = {}
        self.access_order = []

    def put(self, key: int, value: int) -> None:
        if key in self.cache:
            self.cache[key] = (value, time.time())
            self.access_order.remove(key)
            self.access_order.append(key)
            return
        if len(self.cache) >= self.capacity:
            oldest_key = self.access_order.pop(0)
            del self.cache[oldest_key]
        self.cache[key] = (value, time.time())
        self.access_order.append(key)

    def get(self, key: int) -> int:
        if key not in self.cache:
            return -1
        value, timestamp = self.cache[key]
        if time.time() - timestamp > self.ttl:
            del self.cache[key]
            self.access_order.remove(key)
            return -1
        self.access_order.remove(key)
        self.access_order.append(key)
        return value
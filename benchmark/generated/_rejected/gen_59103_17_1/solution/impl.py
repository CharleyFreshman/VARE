import time
from collections import OrderedDict

class Cache:
    def __init__(self, capacity: int, ttl: int = 0):
        self.capacity = capacity
        self.ttl = ttl
        self.data = OrderedDict()
        self.timestamps = {}
    
    def put(self, key: int, value: int) -> None:
        if key in self.data:
            del self.data[key]
        elif len(self.data) >= self.capacity:
            self.data.popitem(last=False)
        self.data[key] = value
        self.timestamps[key] = time.time()
    
    def get(self, key: int) -> int:
        if key not in self.data:
            return -1
        if self.ttl > 0 and time.time() - self.timestamps[key] > self.ttl:
            del self.data[key]
            del self.timestamps[key]
            return None
        del self.data[key]
        self.data[key] = self.data.pop(key)
        return self.data[key]
    
    def evict_expired(self) -> int:
        count = 0
        now = time.time()
        for key, ts in list(self.timestamps.items()):
            if self.ttl > 0 and now - ts > self.ttl:
                del self.data[key]
                del self.timestamps[key]
                count += 1
        return count
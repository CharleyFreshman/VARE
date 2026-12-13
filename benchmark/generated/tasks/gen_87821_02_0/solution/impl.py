import time

class Cache:
    def __init__(self, capacity: int, ttl: int = None):
        self.capacity = capacity
        self.ttl = ttl
        self._data = {}
        self._timestamps = {}
        self._size = 0
    
    def get(self, key):
        if key not in self._data:
            return None
        if self.ttl is not None:
            if time.time() - self._timestamps[key] > self.ttl:
                del self._data[key]
                del self._timestamps[key]
                self._size -= 1
                return None
        self._timestamps[key] = time.time()  # 更新访问时间
        return self._data[key]
    
    def put(self, key, value):
        if key in self._data:
            self._data[key] = value
            self._timestamps[key] = time.time()
        else:
            if self._size >= self.capacity:
                oldest_key = min(self._timestamps, key=lambda k: self._timestamps[k])
                del self._data[oldest_key]
                del self._timestamps[oldest_key]
                self._size -= 1
            self._data[key] = value
            self._timestamps[key] = time.time()
            self._size += 1
    
    def size(self):
        return self._size
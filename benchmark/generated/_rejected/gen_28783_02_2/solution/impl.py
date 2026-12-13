import time
from collections import OrderedDict

class Cache:
    def __init__(self, capacity=100, ttl=None):
        self.capacity = capacity
        self.ttl = ttl
        self.data = OrderedDict()
        self.access_times = {}
        self.expire_times = {}

    def put(self, key, value):
        if key in self.data:
            del self.data[key]
        elif len(self.data) >= self.capacity:
            oldest_key = next(iter(self.data))
            del self.data[oldest_key]
            if oldest_key in self.access_times:
                del self.access_times[oldest_key]
            if oldest_key in self.expire_times:
                del self.expire_times[oldest_key]
        self.data[key] = value
        self.access_times[key] = time.time()
        if self.ttl is not None:
            self.expire_times[key] = time.time() + self.ttl

    def get(self, key):
        if key not in self.data:
            return None
        current_time = time.time()
        if key in self.expire_times and current_time > self.expire_times[key]:
            del self.data[key]
            if key in self.access_times:
                del self.access_times[key]
            if key in self.expire_times:
                del self.expire_times[key]
            return None
        self.access_times[key] = current_time
        self.data.move_to_end(key)
        return self.data[key]
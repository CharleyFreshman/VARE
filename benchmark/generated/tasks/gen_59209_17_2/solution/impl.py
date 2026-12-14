import time

class TTLCache:
    def __init__(self, ttl):
        self.ttl = ttl
        self.data = {}
        self.timestamps = {}

    def set(self, key, value):
        self.data[key] = value
        self.timestamps[key] = time.time()

    def get(self, key):
        if key not in self.data:
            return None
        if time.time() - self.timestamps[key] > self.ttl:
            del self.data[key]
            del self.timestamps[key]
            return None
        return self.data[key]

    def delete(self, key):
        if key in self.data:
            del self.data[key]
            del self.timestamps[key]
class LRUCache:
    def __init__(self, capacity):
        self.capacity = capacity
        self._data = {}
        self.hits = 0
        self.misses = 0

    def get(self, key):
        return self._data.get(key)

    def put(self, key, value):
        self._data[key] = value

    def size(self):
        return len(self._data)

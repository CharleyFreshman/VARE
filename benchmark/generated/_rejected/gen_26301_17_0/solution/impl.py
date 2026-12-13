from collections import OrderedDict

class Cache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self._data = OrderedDict()

    def get(self, key):
        if key in self._data:
            self._data.move_to_end(key)
            return self._data[key]
        return -1

    def put(self, key, value):
        if key in self._data:
            self._data[key] = value
            self._data.move_to_end(key)
        else:
            if len(self._data) >= self.capacity:
                self._data.popitem(last=False)
            self._data[key] = value

    def evict(self):
        if self._data:
            return self._data.popitem(last=False)[0]
        return None
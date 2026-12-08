class Counter:
    def __init__(self):
        self._total = 0

    def add(self, n):
        self._total = self._total + n

    def value(self):
        return self._total

    def reset(self):
        self._total = 0

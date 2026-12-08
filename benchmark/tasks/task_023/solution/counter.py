import threading


def _check(n):
    if not isinstance(n, int) or isinstance(n, bool):
        raise ValueError(f"非法数字: {n!r}")
    if n <= 0:
        raise ValueError(f"必须为正整数: {n}")


class Counter:
    def __init__(self):
        self._lock = threading.Lock()
        self._total = 0

    def add(self, n):
        _check(n)
        with self._lock:
            self._total += n

    def commit(self, numbers):
        batch = list(numbers)
        for n in batch:
            _check(n)
        with self._lock:
            self._total += sum(batch)

    def value(self):
        with self._lock:
            return self._total

    def reset(self):
        with self._lock:
            self._total = 0

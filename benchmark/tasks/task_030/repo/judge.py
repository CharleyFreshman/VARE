import re
import threading
import time

NUM_RE = re.compile(r"\d+(?:\.\d+)?")
NEG_RE = re.compile(r"\b(not|no|never|without|none|cannot)\b")


class RetryPolicy:
    def __init__(self, max_attempts=3, base_delay=0.5, max_delay=8.0):
        self.max_attempts = max_attempts
        self.base_delay = base_delay
        self.max_delay = max_delay

    def delay(self, attempt):
        return min(self.base_delay * 2 ** attempt, self.max_delay)


class Judge:
    def __init__(self, backends, policy=None, sleep=time.sleep):
        self.backends = list(backends)
        self.policy = policy or RetryPolicy()
        self.sleep = sleep
        self.lock = threading.Lock()
        self.dead = set()
        self.errors = []

    def label(self, statement, passages):
        for b in self.backends:
            try:
                got = b.ask(statement, passages)
                if got in (0, 1):
                    return int(got)
                raise ValueError("输出无法解析")
            except Exception as e:
                with self.lock:
                    self.dead.add(b.name)
                    self.errors.append({"backend": b.name, "message": str(e)})
        return self._rule(statement, passages)

    @staticmethod
    def _rule(statement, passages):
        text = " ".join(p[2] for p in passages)
        nums_missing = bool(set(NUM_RE.findall(statement)) - set(NUM_RE.findall(text)))
        neg = bool(NEG_RE.search(statement.lower())) != bool(NEG_RE.search(text.lower()))
        return 0 if (nums_missing or neg) else 1

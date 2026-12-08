import re
import threading
import time

from backends import BackendUnavailable, BadOutput, RateLimited, ServerError

NUM_RE = re.compile(r"\d+(?:\.\d+)?")
NEG_RE = re.compile(r"\b(not|no|never|without|none|cannot)\b")
SECRET_RE = re.compile(r"sk-[A-Za-z0-9_\-]+")


def _scrub(text):
    return SECRET_RE.sub("sk-***", text or "")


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

    def _record(self, name, err, attempt):
        entry = {"backend": name, "error_type": type(err).__name__,
                 "attempt": attempt, "message": _scrub(str(err))}
        with self.lock:
            self.errors.append(entry)

    def label(self, statement, passages):
        for b in self.backends:
            with self.lock:
                if b.name in self.dead:
                    continue
            for attempt in range(self.policy.max_attempts):
                try:
                    got = b.ask(statement, passages)
                    if got in (0, 1):
                        return int(got)
                    raise BadOutput("输出无法解析")
                except BadOutput as e:
                    self._record(b.name, e, attempt)
                    break
                except BackendUnavailable as e:
                    self._record(b.name, e, attempt)
                    with self.lock:
                        self.dead.add(b.name)
                    break
                except (RateLimited, ServerError) as e:
                    self._record(b.name, e, attempt)
                    if attempt == self.policy.max_attempts - 1:
                        break
                    self.sleep(self.policy.delay(attempt))
        return self._rule(statement, passages)

    @staticmethod
    def _rule(statement, passages):
        text = " ".join(p[2] for p in passages)
        nums_missing = bool(set(NUM_RE.findall(statement)) - set(NUM_RE.findall(text)))
        neg = bool(NEG_RE.search(statement.lower())) != bool(NEG_RE.search(text.lower()))
        return 0 if (nums_missing or neg) else 1

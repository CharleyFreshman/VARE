from retry import retry


class FlakyClient:
    def __init__(self, failures):
        self.failures = failures
        self.calls = 0

    @retry(times=3, backoff=0.01, exceptions=(ConnectionError,))
    def fetch(self, key):
        self.calls += 1
        if self.calls <= self.failures:
            raise ConnectionError(f"boom {key}")
        return f"ok:{key}"

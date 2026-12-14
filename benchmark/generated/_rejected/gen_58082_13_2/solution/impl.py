class TokenBucket:
    def __init__(self, rate, capacity):
        self.rate = rate
        self.capacity = capacity
        self.tokens = capacity
        self.last_refill = 0
    
    def _refill(self, now):
        if self.last_refill == 0:
            self.last_refill = now
            return
        elapsed = now - self.last_refill
        new_tokens = elapsed * self.rate
        self.tokens = min(self.capacity, self.tokens + new_tokens)
        self.last_refill = now
    
    def get_tokens(self, requested, now):
        self._refill(now)
        if self.tokens >= requested:
            self.tokens -= requested
            return requested
        result = self.tokens
        self.tokens = 0
        return result
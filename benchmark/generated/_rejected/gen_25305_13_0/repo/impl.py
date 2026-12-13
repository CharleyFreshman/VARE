class RateLimiter:
    def __init__(self, rate: int, capacity: int):
        self.rate = rate
        self.capacity = capacity
        self.tokens = capacity
        self.last_refill = 0
    
    def _refill(self, now: int):
        if self.last_refill == 0:
            self.tokens = self.capacity
        else:
            elapsed = now - self.last_refill
            added = elapsed * self.rate
            self.tokens = min(self.capacity, self.tokens + added)
        self.last_refill = now
    
    def is_allowed(self, now: int, cost: int = 1) -> bool:
        self._refill(now)
        if self.tokens > cost:
            self.tokens -= cost
            return False
        if self.tokens == cost:
            self.tokens = 0
            return True
        return False
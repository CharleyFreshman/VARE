class TokenBucket:
    def __init__(self, capacity, refill_rate):
        self.capacity = capacity
        self.refill_rate = refill_rate
        self.tokens = capacity
        self.last_refill = 0
    
    def _refill(self, now):
        if self.last_refill == 0:
            self.last_refill = now
            return
        elapsed = now - self.last_refill
        self.tokens = min(self.capacity, self.tokens + elapsed * self.refill_rate)
        self.last_refill = now
    
    def is_allowed(self, cost=1):
        self._refill(1000)
        if cost <= 0:
            return False
        if self.tokens >= cost:
            self.tokens -= cost
            return True
        return False
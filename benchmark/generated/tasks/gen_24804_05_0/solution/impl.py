class SlidingWindowStats:
    def __init__(self, window_size: int):
        self.window_size = window_size
        self.data = []
    
    def add(self, value: float):
        if self.window_size == 0:
            return
        self.data.append(value)
        if len(self.data) > self.window_size:
            self.data.pop(0)
    
    def mean(self) -> float:
        if len(self.data) == 0:
            return 0.0
        return sum(self.data) / len(self.data)
    
    def variance(self) -> float:
        if len(self.data) == 0:
            return 0.0
        m = self.mean()
        return sum((x - m) ** 2 for x in self.data) / len(self.data)
    
    def total(self) -> float:
        if len(self.data) == 0:
            return 0.0
        return sum(self.data)
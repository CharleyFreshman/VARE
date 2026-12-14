class SlidingWindowStats:
    def __init__(self, size):
        self.size = size
        self.data = []
    
    def add(self, value):
        self.data.append(value)
        if len(self.data) > self.size:
            self.data = self.data[-self.size:]
    
    def mean(self):
        if not self.data:
            return 0
        return sum(self.data) / len(self.data)
    
    def get_window(self):
        if len(self.data) < self.size:
            return self.data[:]
        return self.data[-self.size:]
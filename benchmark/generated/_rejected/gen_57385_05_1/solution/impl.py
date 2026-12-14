class SlidingWindow:
    def __init__(self, size):
        self.size = size
        self.data = []
    
    def add(self, value):
        self.data.append(value)
        if len(self.data) > self.size:
            self.data.pop(0)
    
    def average(self):
        if not self.data:
            return 0
        window = self.data[-self.size:] if len(self.data) > self.size else self.data
        return sum(window) / len(window)
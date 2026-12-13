class IntervalTree:
    def __init__(self):
        self.intervals = []
    
    def insert(self, start, end, value):
        self.intervals.append((start, end, value))
    
    def query(self, start, end):
        result = []
        for s, e, v in self.intervals:
            if s >= start and e <= end:
                result.append((s, e, v))
        return result

class IntervalTree:
    def __init__(self):
        self.intervals = []
    
    def insert(self, start, end, value):
        self.intervals.append((start, end, value))
    
    def query(self, start, end):
        res = []
        for s, e, v in self.intervals:
            if s < end and start < e:
                res.append((s, e, v))
            elif start >= s and end <= e:
                res.append((s, e, v))
        return res
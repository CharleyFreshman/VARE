class IntervalTree:
    def __init__(self):
        self.intervals = []
        self.max_end = 0
    
    def insert(self, start, end, value):
        self.intervals.append((start, end, value))
        if end > self.max_end:
            self.max_end = end
    
    def query(self, point):
        result = []
        for start, end, value in self.intervals:
            if start <= point <= end:
                result.append(value)
        return result
    
    def query_range(self, qstart, qend):
        result = []
        for start, end, value in self.intervals:
            if start <= qend and end >= qstart:
                result.append(value)
        return result
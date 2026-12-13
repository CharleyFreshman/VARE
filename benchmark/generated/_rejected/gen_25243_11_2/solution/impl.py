class IntervalTree:
    def __init__(self):
        self.intervals = []
    
    def insert(self, start, end):
        self.intervals.append((start, end))
    
    def query(self, qstart, qend):
        result = []
        for s, e in self.intervals:
            if s >= qstart and e <= qend:
                result.append((s, e))
            elif s < qstart and e > qstart:
                result.append((s, e))
            elif s < qend and e > qend:
                result.append((s, e))
            elif s <= qstart and e >= qend:
                result.append((s, e))
        return result
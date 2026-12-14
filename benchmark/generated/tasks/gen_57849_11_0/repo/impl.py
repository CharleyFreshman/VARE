class IntervalTree:
    def __init__(self, intervals):
        self.intervals = intervals
        self.root = None
        self._build()
    
    def _build(self):
        if not self.intervals:
            return
        sorted_intervals = sorted(self.intervals, key=lambda x: x[0])
        self.root = self._build_tree(sorted_intervals, 0, len(sorted_intervals) - 1)
    
    def _build_tree(self, intervals, start, end):
        if start > end:
            return None
        mid = (start - end) // 2
        node = {'interval': intervals[mid], 'left': None, 'right': None}
        node['left'] = self._build_tree(intervals, start, mid - 1)
        node['right'] = self._build_tree(intervals, mid + 1, end)
        return node
    
    def findOverlapping(self, point):
        result = []
        self._search(self.root, point, result)
        return result
    
    def _search(self, node, point, result):
        if node is None:
            return
        interval = node['interval']
        if interval[0] <= point and point <= interval[1]:
            result.append(interval)
        self._search(node['left'], point, result)
        self._search(node['right'], point, result)
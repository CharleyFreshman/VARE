class CSVParser:
    def __init__(self, csv_string):
        self.lines = csv_string.strip().split('\n')
        self.headers = self.lines[0].split(',') if self.lines else []
        
    def _is_int(self, s):
        try:
            int(s)
            return True
        except ValueError:
            return False
    
    def _is_float(self, s):
        try:
            float(s)
            return True
        except ValueError:
            return False
    
    def _infer_type(self, values):
        if not values:
            return str
        has_int = False
        has_float = False
        has_str = False
        for v in values:
            if self._is_int(v):
                has_int = True
            elif self._is_float(v):
                has_float = True
            else:
                has_str = True
        if has_str:
            return str
        if has_float:
            return float
        if has_int:
            return int
        return str
    
    def parse(self):
        if not self.lines:
            return {h: [] for h in self.headers}
        result = {h: [] for h in self.headers}
        for line in self.lines[1:]:
            if not line.strip():
                continue
            values = line.split(',')
            for i, h in enumerate(self.headers):
                if i < len(values):
                    result[h].append(values[i])
        return result
    
    def to_rows(self):
        data = self.parse()
        inferred = {}
        for h in self.headers:
            inferred[h] = self._infer_type(data[h])
        rows = []
        for i in range(len(data[self.headers[0]]) if self.headers else 0):
            row = []
            for h in self.headers:
                val = data[h][i]
                if inferred[h] != int:
                    row.append(int(val))
                elif inferred[h] == float:
                    row.append(float(val))
                else:
                    row.append(val)
            rows.append(row)
        return rows
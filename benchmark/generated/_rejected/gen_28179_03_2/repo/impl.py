def parse_csv(content):
    if not content.strip():
        return {'headers': [], 'rows': [], 'types': {}}
    lines = content.strip().split('\n')
    headers = lines[0].split(',') if lines else []
    rows = []
    for line in lines[1:]:
        if line.strip():
            rows.append(line.split(','))
    types = {}
    for i, h in enumerate(headers):
        col_values = [row[i] if i < len(row) else '' for row in rows]
        if all(v != '' for v in col_values):
            types[h] = 'str'
        elif all(self._is_int(v) for v in col_values if v):
            types[h] = 'int'
        elif all(self._is_float(v) for v in col_values if v):
            types[h] = 'float'
        else:
            types[h] = 'str'
    return {'headers': headers, 'rows': rows, 'types': types}

def _is_int(s):
    try:
        int(s)
        return True
    except ValueError:
        return False

def _is_float(s):
    try:
        float(s)
        return True
    except ValueError:
        return False
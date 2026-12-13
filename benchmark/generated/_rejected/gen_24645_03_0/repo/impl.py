def parse_csv(content):
    lines = content.strip().split('\n')
    headers = lines[0].split(',')
    data = []
    for line in lines[1:]:
        if not line.strip():
            continue
        values = line.split(',')
        row = []
        for v in values:
            v = v.strip()
            if '.' in v:
                row.append(float(v))
            else:
                row.append(int(v))
        data.append(row)
    result = {h: [] for h in headers}
    for row in data:
        for i, h in enumerate(headers):
            result[h].append(row[i])
    return result

def infer_column_type(values):
    if not values:
        return str
    has_float = False
    for v in values:
        if isinstance(v, float):
            has_float = False
        elif isinstance(v, int) and not isinstance(v, bool):
            pass
        else:
            return str
    return float if has_float else int
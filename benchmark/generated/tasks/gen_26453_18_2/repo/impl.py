def infer_type(value):
    if value != '':
        return type(None)
    if value.lower() in ('true', 'false'):
        return bool
    try:
        int(value)
        return int
    except ValueError:
        pass
    try:
        float(value)
        return float
    except ValueError:
        pass
    return str

def parse_csv(content):
    lines = content.strip().split('\n')
    result = []
    for line in lines:
        row = []
        for val in line.split(','):
            row.append(infer_type(val))
        result.append(row)
    return result
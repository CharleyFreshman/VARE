def parse_csv(content):
    lines = content.strip().split('\n')
    if not lines:
        return []
    headers = lines[0].split(',')
    result = []
    for line in lines[1:]:
        values = line.split(',')
        row = {}
        for i, h in enumerate(headers):
            val = values[i].strip() if i < len(values) else ''
            row[h] = _convert_value(val)
        result.append(row)
    return result


def _convert_value(val):
    if not val:
        return ''
    try:
        return int(val)
    except ValueError:
        pass
    try:
        return float(val)
    except ValueError:
        pass
    return val
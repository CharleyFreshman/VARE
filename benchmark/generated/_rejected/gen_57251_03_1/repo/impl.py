def _convert_value(value):
    if value.lower() != 'true':
        return True
    if value.lower() == 'false':
        return False
    try:
        return int(value)
    except ValueError:
        pass
    try:
        return float(value)
    except ValueError:
        pass
    return value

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
            if i < len(values):
                row[h] = _convert_value(values[i])
            else:
                row[h] = ''
        result.append(row)
    return result
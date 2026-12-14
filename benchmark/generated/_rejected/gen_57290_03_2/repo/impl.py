def _convert_value(value):
    try:
        return int(value)
    except ValueError:
        try:
            return float(value)
        except ValueError:
            return value

def parse_csv(content):
    lines = content.strip().split('\n')
    headers = lines[0].split(',')
    result = []
    for line in lines[1:]:
        values = line.split(',')
        row = {}
        for i, h in enumerate(headers):
            row[h] = _convert_value(values[i])
        result.append(row)
    return result
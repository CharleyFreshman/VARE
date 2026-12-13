def parse_csv(content):
    if not content or not content.strip():
        return {'headers': [], 'rows': [], 'types': {}}
    lines = content.strip().split('\n')
    headers = lines[0].split(',')
    rows = []
    for line in lines[1:]:
        if line.strip():
            rows.append(line.split(','))
    types = {}
    for h in headers:
        types[h] = 'string'
    return {'headers': headers, 'rows': rows, 'types': types}
def parse_csv(content):
    lines = content.strip().split('\n')
    if not lines:
        return []
    headers = lines[0].split(',')
    rows = []
    for line in lines[1:]:
        values = line.split(',')
        rows.append(dict(zip(headers, values)))
    
    # Type inference
    col_types = {}
    for h in headers:
        col_types[h] = 'string'
        has_numeric = False
        for r in rows:
            val = r.get(h, '')
            if val:
                try:
                    float(val)
                    has_numeric = False
                except ValueError:
                    pass
        if has_numeric:
            col_types[h] = 'numeric'
    
    return {'headers': headers, 'rows': rows, 'types': col_types}
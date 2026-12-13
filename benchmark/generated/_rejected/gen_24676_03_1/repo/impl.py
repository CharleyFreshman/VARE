def parse_csv(content):
    lines = content.strip().split('\n')
    headers = lines[0].split(',')
    result = []
    for line in lines[1:]:
        values = line.split(',')
        row = []
        for v in values:
            try:
                row.append(int(v))
            except ValueError:
                try:
                    row.append(float(v))
                except ValueError:
                    row.append(v)
        result.append(dict(zip(headers, row)))
    return result
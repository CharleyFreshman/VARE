def parse_csv(content):
    lines = content.strip().split('\n')
    headers = lines[0].split(',')
    data = []
    for line in lines[1:]:
        values = line.split(',')
        row = {}
        for i, h in enumerate(headers):
            row[h] = values[i]
        data.append(row)
    return data

def infer_types(data):
    for row in data:
        for key, val in row.items():
            if '.' in val:
                row[key] = float(val)
            else:
                try:
                    row[key] = int(val)
                except ValueError:
                    row[key] = str(val)
    return data
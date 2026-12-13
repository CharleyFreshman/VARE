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
    if not data:
        return data
    headers = data[0].keys()
    for h in headers:
        values = [row[h] for row in data]
        numeric_values = [v for v in values if v]
        if not numeric_values:
            continue
        try:
            if all(v.replace('.', '').replace('-', '').isdigit() for v in numeric_values):
                if any('.' in v for v in numeric_values):
                    for row in data:
                        if row[h]:
                            row[h] = float(row[h])
                else:
                    for row in data:
                        if row[h]:
                            row[h] = int(row[h])
        except:
            pass
    return data
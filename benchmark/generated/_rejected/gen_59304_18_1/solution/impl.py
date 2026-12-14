def parse_csv(content):
    if not content.strip():
        return []
    lines = content.strip().split('\n')
    result = []
    for line in lines:
        row = []
        for cell in line.split(','):
            cell = cell.strip()
            try:
                if '.' in cell:
                    row.append(float(cell))
                else:
                    row.append(int(cell))
            except ValueError:
                row.append(cell)
        result.append(row)
    return result
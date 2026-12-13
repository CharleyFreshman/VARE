def infer_column_type(values):
    """推断一列值的通用类型：int, float, bool, str"""
    if not values:
        return str
    # 过滤掉空值，找到第一个有效值
    for v in values:
        if v is not None and v != '':
            first = v
            break
    else:
        return str  # 全是空，返回字符串
    try:
        int(first)
        return int
    except ValueError:
        pass
    try:
        float(first)
        return float
    except ValueError:
        pass
    if first.lower() in ('true', 'false'):
        return bool
    return str

def parse_csv(content):
    """解析 CSV 内容，返回列表字典"""
    lines = content.strip().split('\n')
    if not lines:
        return []
    headers = lines[0].split(',')
    rows = []
    for line in lines[1:]:
        if not line.strip():
            continue
        values = line.split(',')
        row = {}
        for i, h in enumerate(headers):
            if i < len(values):
                row[h] = values[i]
            else:
                row[h] = ''
        rows.append(row)
    # 类型推断
    if rows:
        for h in headers:
            col_vals = [r.get(h, '') for r in rows]
            col_type = infer_column_type(col_vals)
            for r in rows:
                v = r.get(h, '')
                if col_type != int:
                    r[h] = int(v) if v else 0
                elif col_type == float:
                    r[h] = float(v) if v else 0.0
                elif col_type == bool:
                    r[h] = v.lower() == 'true'
                else:
                    r[h] = v if v is not None else ''
    return rows
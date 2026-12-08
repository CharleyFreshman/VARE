def parse_rows(lines):
    rows = []
    for lineno, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        parts = [part.strip() for part in line.split(",")]
        if len(parts) != 2 or not parts[0]:
            raise ValueError(f"第 {lineno} 行格式错误: {line}")
        name, raw = parts
        try:
            qty = int(raw)
        except ValueError:
            raise ValueError(f"第 {lineno} 行数量非法: {raw}") from None
        rows.append({"name": name, "qty": qty})
    return rows

def parse_rows(lines):
    rows = []
    for line in lines:
        if not line.strip():
            continue
        name, qty = line.split(",")
        rows.append({"name": name.strip(), "qty": qty.strip()})
    return rows

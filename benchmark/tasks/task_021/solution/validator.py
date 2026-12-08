def validate(rows, limit=100):
    merged = {}
    for row in rows:
        qty = row["qty"]
        if qty <= 0:
            raise ValueError(f"数量必须为正: {row['name']}")
        if qty > limit:
            raise ValueError(f"超额: {row['name']}")
        merged[row["name"]] = merged.get(row["name"], 0) + qty
    return [{"name": name, "qty": qty} for name, qty in merged.items()]

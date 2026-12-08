def validate(rows, limit=100):
    checked = []
    for row in rows:
        qty = row["qty"]
        if qty > limit:
            raise ValueError(f"超额: {row['name']}")
        checked.append(row)
    return checked

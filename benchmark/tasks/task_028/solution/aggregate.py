def by_category(rows):
    totals = {}
    for row in rows:
        try:
            amount = float(row.get("amount", ""))
        except ValueError:
            continue
        if amount <= 0:
            continue
        category = row.get("category", "")
        totals[category] = totals.get(category, 0.0) + amount
    return totals

def by_category(rows):
    totals = {}
    for row in rows:
        totals[row["category"]] = totals.get(row["category"], 0) + float(row["amount"])
    return totals

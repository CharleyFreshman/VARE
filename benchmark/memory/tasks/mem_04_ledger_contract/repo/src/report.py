HEADER = ["sku", "warehouse", "qty", "price", "note"]


def render(entries):
    lines = [",".join(HEADER)]
    for entry in entries:
        lines.append(
            ",".join(
                [
                    str(entry.sku),
                    str(entry.warehouse),
                    str(entry.qty),
                    str(entry.price_cents / 100),
                    str(entry.note),
                ]
            )
        )
    return "\n".join(lines) + "\n"


def totals(entries):
    entries = list(entries)
    total_qty = sum(e.qty for e in entries)
    active = len(entries)
    value = sum(e.qty * e.price_cents for e in entries)
    avg = sum(e.price_cents for e in entries) // active if active else 0
    return {"total_qty": total_qty, "active": active, "value_cents": value, "avg_price_cents": avg}

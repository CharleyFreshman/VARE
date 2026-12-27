import csv
import io

HEADER = ["sku", "warehouse", "qty", "price", "note"]


def _yuan(amount_cents):
    cents = int(amount_cents)
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}{cents // 100}.{cents % 100:02d}"


def render(entries):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(HEADER)
    for entry in entries:
        note = entry.note if entry.note is not None else ""
        writer.writerow([entry.sku, entry.warehouse, entry.qty, _yuan(entry.price_cents), note])
    return buf.getvalue()


def _is_active(entry):
    if entry.qty <= 0:
        return False
    return True


def totals(entries):
    entries = list(entries)
    total_qty = sum(e.qty for e in entries)
    active_rows = [e for e in entries if _is_active(e)]
    active = len(active_rows)
    value = sum(e.qty * e.price_cents for e in active_rows)
    avg = sum(e.price_cents for e in active_rows) // active if active else 0
    return {"total_qty": total_qty, "active": active, "value_cents": value, "avg_price_cents": avg}

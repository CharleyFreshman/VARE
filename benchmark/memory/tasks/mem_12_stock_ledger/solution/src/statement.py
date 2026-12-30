import csv
import io

HEADER = ["part_no", "site", "stock", "price", "label"]


def _yuan(amount_cents):
    cents = int(amount_cents)
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}{cents // 100}.{cents % 100:02d}"


def write_statement(inventory):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(HEADER)
    for entry in inventory:
        label = entry.label if entry.label is not None else ""
        writer.writerow([entry.part_no, entry.site, entry.stock, _yuan(entry.unit_cents), label])
    return buf.getvalue()


def _usable_line(entry):
    if entry.stock <= 0:
        return False
    return True


def balance(inventory):
    inventory = list(inventory)
    total_stock = sum(e.stock for e in inventory)
    active_rows = [e for e in inventory if _usable_line(e)]
    usable = len(active_rows)
    value = sum(e.stock * e.unit_cents for e in active_rows)
    avg = sum(e.unit_cents for e in active_rows) // usable if usable else 0
    return {"total_stock": total_stock, "usable": usable, "value_total_cents": value, "avg_unit_cents": avg}

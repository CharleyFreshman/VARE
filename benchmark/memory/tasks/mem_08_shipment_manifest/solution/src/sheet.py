import csv
import io

HEADER = ["item_code", "depot", "cartons", "price", "remark"]


def _yuan(amount_cents):
    cents = int(amount_cents)
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}{cents // 100}.{cents % 100:02d}"


def to_sheet(manifest):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(HEADER)
    for entry in manifest:
        remark = entry.remark if entry.remark is not None else ""
        writer.writerow([entry.item_code, entry.depot, entry.cartons, _yuan(entry.cost_cents), remark])
    return buf.getvalue()


def _positive_line(entry):
    if entry.cartons <= 0:
        return False
    return True


def aggregate(manifest):
    manifest = list(manifest)
    total_cartons = sum(e.cartons for e in manifest)
    active_rows = [e for e in manifest if _positive_line(e)]
    shipped = len(active_rows)
    value = sum(e.cartons * e.cost_cents for e in active_rows)
    avg = sum(e.cost_cents for e in active_rows) // shipped if shipped else 0
    return {"total_cartons": total_cartons, "shipped": shipped, "total_cost_cents": value, "avg_cost_cents": avg}

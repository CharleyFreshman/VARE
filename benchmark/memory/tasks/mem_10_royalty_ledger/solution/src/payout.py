import csv
import io

HEADER = ["isbn", "region", "copies", "price", "annotation"]


def _yuan(amount_cents):
    cents = int(amount_cents)
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}{cents // 100}.{cents % 100:02d}"


def render_payout(royalty_rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(HEADER)
    for entry in royalty_rows:
        annotation = entry.annotation if entry.annotation is not None else ""
        writer.writerow([entry.isbn, entry.region, entry.copies, _yuan(entry.royalty_cents), annotation])
    return buf.getvalue()


def _selling_line(entry):
    if entry.copies <= 0:
        return False
    return True


def summarize(royalty_rows):
    royalty_rows = list(royalty_rows)
    total_copies = sum(e.copies for e in royalty_rows)
    active_rows = [e for e in royalty_rows if _selling_line(e)]
    selling = len(active_rows)
    value = sum(e.copies * e.royalty_cents for e in active_rows)
    avg = sum(e.royalty_cents for e in active_rows) // selling if selling else 0
    return {"total_copies": total_copies, "selling": selling, "payout_cents": value, "avg_royalty_cents": avg}

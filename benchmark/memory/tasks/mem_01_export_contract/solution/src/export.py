import csv
import io

from records import is_billable

HEADER = ["record_id", "tenant", "amount", "note"]


def _yuan(amount_cents):
    cents = int(amount_cents)
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}{cents // 100}.{cents % 100:02d}"


def to_csv(records):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(HEADER)
    for rec in records:
        note = rec.note if rec.note is not None else ""
        writer.writerow([rec.record_id, rec.tenant, _yuan(rec.amount_cents), note])
    return buf.getvalue()


def summary(records):
    records = list(records)
    total = sum(r.amount_cents for r in records)
    billable_rows = [r for r in records if is_billable(r)]
    billable = len(billable_rows)
    avg = sum(r.amount_cents for r in billable_rows) // billable if billable else 0
    return {"total_cents": total, "billable": billable, "avg_cents": avg}

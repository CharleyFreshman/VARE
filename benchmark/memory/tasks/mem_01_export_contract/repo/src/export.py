import csv
import io

from records import is_billable

HEADER = ["record_id", "tenant", "amount", "note"]


def to_csv(records):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(HEADER)
    for rec in records:
        writer.writerow([rec.record_id, rec.tenant, rec.amount_cents // 100, rec.note])
    return buf.getvalue()


def summary(records):
    records = list(records)
    total = sum(r.amount_cents for r in records)
    billable = len(records)
    avg = total // billable if billable else 0
    return {"total_cents": total, "billable": billable, "avg_cents": avg}

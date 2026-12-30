import csv
import io

from payloads import is_chargeable

HEADER = ["entry_id", "org", "fee", "memo"]


def _money(fee_cents):
    cents = int(fee_cents)
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}{cents // 100}.{cents % 100:02d}"


def render_csv(payloads):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(HEADER)
    for rec in payloads:
        memo = rec.memo if rec.memo is not None else ""
        writer.writerow([rec.entry_id, rec.org, _money(rec.fee_cents), memo])
    return buf.getvalue()


def totals(payloads):
    payloads = list(payloads)
    total = sum(r.fee_cents for r in payloads)
    billable_rows = [r for r in payloads if is_chargeable(r)]
    chargeable = len(billable_rows)
    avg = sum(r.fee_cents for r in billable_rows) // chargeable if chargeable else 0
    return {"total_fee_cents": total, "chargeable": chargeable, "avg_fee_cents": avg}

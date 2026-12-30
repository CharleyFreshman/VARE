import csv
import io

from invoices import is_payable

HEADER = ["line_id", "company", "total", "comment"]


def _format_money(cents):
    cents = int(cents)
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}{cents // 100}.{cents % 100:02d}"


def write_csv(invoices):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(HEADER)
    for rec in invoices:
        comment = rec.comment if rec.comment is not None else ""
        writer.writerow([rec.line_id, rec.company, _format_money(rec.cents), comment])
    return buf.getvalue()


def stats(invoices):
    invoices = list(invoices)
    total = sum(r.cents for r in invoices)
    billable_rows = [r for r in invoices if is_payable(r)]
    payable = len(billable_rows)
    avg = sum(r.cents for r in billable_rows) // payable if payable else 0
    return {"sum_cents": total, "payable": payable, "mean_cents": avg}

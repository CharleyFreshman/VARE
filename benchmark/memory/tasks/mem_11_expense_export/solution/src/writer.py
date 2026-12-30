import csv
import io

from expenses import is_reimbursable

HEADER = ["voucher_id", "department", "charge", "detail"]


def _as_money(expense_cents):
    cents = int(expense_cents)
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}{cents // 100}.{cents % 100:02d}"


def to_csv_text(expenses):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(HEADER)
    for rec in expenses:
        detail = rec.detail if rec.detail is not None else ""
        writer.writerow([rec.voucher_id, rec.department, _as_money(rec.expense_cents), detail])
    return buf.getvalue()


def rollup(expenses):
    expenses = list(expenses)
    total = sum(r.expense_cents for r in expenses)
    billable_rows = [r for r in expenses if is_reimbursable(r)]
    reimbursable = len(billable_rows)
    avg = sum(r.expense_cents for r in billable_rows) // reimbursable if reimbursable else 0
    return {"total_expense_cents": total, "reimbursable": reimbursable, "avg_expense_cents": avg}

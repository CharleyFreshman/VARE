HEADER = ["voucher_id", "department", "charge", "detail"]


def to_csv_text(expenses):
    lines = [",".join(HEADER)]
    for rec in expenses:
        lines.append(
            ",".join(
                [
                    str(rec.voucher_id),
                    str(rec.department),
                    str(rec.expense_cents / 100),
                    str(rec.detail),
                ]
            )
        )
    return "\n".join(lines) + "\n"


def rollup(expenses):
    expenses = list(expenses)
    total = sum(r.expense_cents for r in expenses)
    reimbursable = len(expenses)
    avg = total // reimbursable if reimbursable else 0
    return {"total_expense_cents": total, "reimbursable": reimbursable, "avg_expense_cents": avg}

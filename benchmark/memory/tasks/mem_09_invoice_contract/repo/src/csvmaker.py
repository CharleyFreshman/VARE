HEADER = ["line_id", "company", "total", "comment"]


def write_csv(invoices):
    lines = [",".join(HEADER)]
    for rec in invoices:
        lines.append(
            ",".join(
                [
                    str(rec.line_id),
                    str(rec.company),
                    str(rec.cents / 100),
                    str(rec.comment),
                ]
            )
        )
    return "\n".join(lines) + "\n"


def stats(invoices):
    invoices = list(invoices)
    total = sum(r.cents for r in invoices)
    payable = len(invoices)
    avg = total // payable if payable else 0
    return {"sum_cents": total, "payable": payable, "mean_cents": avg}

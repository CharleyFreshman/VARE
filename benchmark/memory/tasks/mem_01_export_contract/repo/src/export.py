HEADER = ["record_id", "tenant", "amount", "note"]


def to_csv(records):
    lines = [",".join(HEADER)]
    for rec in records:
        lines.append(
            ",".join(
                [
                    str(rec.record_id),
                    str(rec.tenant),
                    str(rec.amount_cents / 100),
                    str(rec.note),
                ]
            )
        )
    return "\n".join(lines) + "\n"


def summary(records):
    records = list(records)
    total = sum(r.amount_cents for r in records)
    billable = len(records)
    avg = total // billable if billable else 0
    return {"total_cents": total, "billable": billable, "avg_cents": avg}

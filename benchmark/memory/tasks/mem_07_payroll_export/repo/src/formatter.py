HEADER = ["entry_id", "org", "fee", "memo"]


def render_csv(payloads):
    lines = [",".join(HEADER)]
    for rec in payloads:
        lines.append(
            ",".join(
                [
                    str(rec.entry_id),
                    str(rec.org),
                    str(rec.fee_cents / 100),
                    str(rec.memo),
                ]
            )
        )
    return "\n".join(lines) + "\n"


def totals(payloads):
    payloads = list(payloads)
    total = sum(r.fee_cents for r in payloads)
    chargeable = len(payloads)
    avg = total // chargeable if chargeable else 0
    return {"total_fee_cents": total, "chargeable": chargeable, "avg_fee_cents": avg}

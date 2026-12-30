from dataclasses import dataclass


@dataclass(frozen=True)
class InvoiceLine:
    line_id: str
    company: str
    cents: int
    comment: str | None = None


def parse_lines(rows):
    out = []
    for row in rows:
        total = row.get("cents")
        out.append(
            InvoiceLine(
                line_id=str(row["line_id"]),
                company=row.get("company") or "GENERAL",
                cents=int(total) if total is not None and total != "" else 0,
                comment=row.get("comment"),
            )
        )
    return out


def is_payable(record):
    return record.cents > 0

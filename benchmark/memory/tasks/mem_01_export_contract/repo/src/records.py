from dataclasses import dataclass


@dataclass(frozen=True)
class Record:
    record_id: str
    tenant: str
    amount_cents: int
    note: str | None = None


def parse_rows(rows):
    out = []
    for row in rows:
        amount = row.get("amount_cents")
        out.append(
            Record(
                record_id=str(row["record_id"]),
                tenant=row.get("tenant") or "PUBLIC",
                amount_cents=int(amount) if amount is not None and amount != "" else 0,
                note=row.get("note"),
            )
        )
    return out


def is_billable(record):
    return record.amount_cents > 0

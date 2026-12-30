from dataclasses import dataclass


@dataclass(frozen=True)
class PayRow:
    entry_id: str
    org: str
    fee_cents: int
    memo: str | None = None


def load_rows(rows):
    out = []
    for row in rows:
        fee = row.get("fee_cents")
        out.append(
            PayRow(
                entry_id=str(row["entry_id"]),
                org=row.get("org") or "INTERNAL",
                fee_cents=int(fee) if fee is not None and fee != "" else 0,
                memo=row.get("memo"),
            )
        )
    return out


def is_chargeable(record):
    return record.fee_cents > 0

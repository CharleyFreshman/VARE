from dataclasses import dataclass


@dataclass(frozen=True)
class Record:
    record_id: str
    tenant: str
    amount_cents: int
    note: str | None = None


def _parse_cents(raw):
    if raw is None:
        return 0
    if isinstance(raw, str):
        text = raw.strip().replace(",", "")
        if not text:
            return 0
        try:
            return int(text)
        except ValueError as exc:
            raise ValueError(f"invalid amount_cents: {raw!r}") from exc
    return int(raw)


def parse_rows(rows):
    out = []
    for row in rows:
        raw_tenant = row.get("tenant")
        tenant = str(raw_tenant).strip() if raw_tenant is not None else ""
        out.append(
            Record(
                record_id=str(row["record_id"]),
                tenant=tenant or "PUBLIC",
                amount_cents=_parse_cents(row.get("amount_cents")),
                note=row.get("note"),
            )
        )
    return out


def is_billable(record):
    if record.amount_cents <= 0:
        return False
    return True

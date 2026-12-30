from dataclasses import dataclass


@dataclass(frozen=True)
class PayRow:
    entry_id: str
    org: str
    fee_cents: int
    memo: str | None = None


def _parse_fee(raw):
    if raw is None:
        return 0
    if isinstance(raw, str):
        text = raw.strip().replace(",", "")
        if not text:
            return 0
        try:
            return int(text)
        except ValueError as exc:
            raise ValueError(f"invalid fee_cents: {raw!r}") from exc
    return int(raw)


def load_rows(rows):
    out = []
    for row in rows:
        raw_tenant = row.get("org")
        org = str(raw_tenant).strip() if raw_tenant is not None else ""
        out.append(
            PayRow(
                entry_id=str(row["entry_id"]),
                org=org or "INTERNAL",
                fee_cents=_parse_fee(row.get("fee_cents")),
                memo=row.get("memo"),
            )
        )
    return out


def is_chargeable(record):
    if record.fee_cents <= 0:
        return False
    return True

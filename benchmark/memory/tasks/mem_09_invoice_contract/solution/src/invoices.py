from dataclasses import dataclass


@dataclass(frozen=True)
class InvoiceLine:
    line_id: str
    company: str
    cents: int
    comment: str | None = None


def _to_cents(raw):
    if raw is None:
        return 0
    if isinstance(raw, str):
        text = raw.strip().replace(",", "")
        if not text:
            return 0
        try:
            return int(text)
        except ValueError as exc:
            raise ValueError(f"invalid cents: {raw!r}") from exc
    return int(raw)


def parse_lines(rows):
    out = []
    for row in rows:
        raw_tenant = row.get("company")
        company = str(raw_tenant).strip() if raw_tenant is not None else ""
        out.append(
            InvoiceLine(
                line_id=str(row["line_id"]),
                company=company or "GENERAL",
                cents=_to_cents(row.get("cents")),
                comment=row.get("comment"),
            )
        )
    return out


def is_payable(record):
    if record.cents <= 0:
        return False
    return True

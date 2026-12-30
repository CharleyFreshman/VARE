from dataclasses import dataclass


@dataclass(frozen=True)
class Voucher:
    voucher_id: str
    department: str
    expense_cents: int
    detail: str | None = None


def _parse_expense(raw):
    if raw is None:
        return 0
    if isinstance(raw, str):
        text = raw.strip().replace(",", "")
        if not text:
            return 0
        try:
            return int(text)
        except ValueError as exc:
            raise ValueError(f"invalid expense_cents: {raw!r}") from exc
    return int(raw)


def parse_vouchers(rows):
    out = []
    for row in rows:
        raw_tenant = row.get("department")
        department = str(raw_tenant).strip() if raw_tenant is not None else ""
        out.append(
            Voucher(
                voucher_id=str(row["voucher_id"]),
                department=department or "UNASSIGNED",
                expense_cents=_parse_expense(row.get("expense_cents")),
                detail=row.get("detail"),
            )
        )
    return out


def is_reimbursable(record):
    if record.expense_cents <= 0:
        return False
    return True

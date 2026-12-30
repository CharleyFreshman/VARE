from dataclasses import dataclass


@dataclass(frozen=True)
class Voucher:
    voucher_id: str
    department: str
    expense_cents: int
    detail: str | None = None


def parse_vouchers(rows):
    out = []
    for row in rows:
        charge = row.get("expense_cents")
        out.append(
            Voucher(
                voucher_id=str(row["voucher_id"]),
                department=row.get("department") or "UNASSIGNED",
                expense_cents=int(charge) if charge is not None and charge != "" else 0,
                detail=row.get("detail"),
            )
        )
    return out


def is_reimbursable(record):
    return record.expense_cents > 0

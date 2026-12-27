from dataclasses import dataclass


@dataclass(frozen=True)
class Entry:
    sku: str
    warehouse: str
    qty: int
    price_cents: int = 0
    note: str | None = None


def parse_entries(rows):
    out = []
    for row in rows:
        qty = row.get("qty")
        price = row.get("price_cents")
        out.append(
            Entry(
                sku=str(row["sku"]),
                warehouse=row.get("warehouse") or "MAIN",
                qty=int(qty) if qty not in (None, "") else 0,
                price_cents=int(price) if price not in (None, "") else 0,
                note=row.get("note"),
            )
        )
    return out

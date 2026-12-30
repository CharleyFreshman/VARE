from dataclasses import dataclass


@dataclass(frozen=True)
class StockLine:
    part_no: str
    site: str
    stock: int
    unit_cents: int = 0
    label: str | None = None


def parse_stock(rows):
    out = []
    for row in rows:
        stock = row.get("stock")
        price = row.get("unit_cents")
        out.append(
            StockLine(
                part_no=str(row["part_no"]),
                site=row.get("site") or "CENTRAL",
                stock=int(stock) if stock not in (None, "") else 0,
                unit_cents=int(price) if price not in (None, "") else 0,
                label=row.get("label"),
            )
        )
    return out

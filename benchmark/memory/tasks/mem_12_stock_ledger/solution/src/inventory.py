from dataclasses import dataclass


@dataclass(frozen=True)
class StockLine:
    part_no: str
    site: str
    stock: int
    unit_cents: int = 0
    label: str | None = None


def _parse_stock(raw):
    if raw is None:
        return 0
    if isinstance(raw, str):
        text = raw.strip().replace(",", "")
        if not text:
            return 0
        try:
            return int(text)
        except ValueError as exc:
            raise ValueError(f"invalid stock: {raw!r}") from exc
    return int(raw)


def parse_stock(rows):
    out = []
    for row in rows:
        raw_warehouse = row.get("site")
        site = str(raw_warehouse).strip() if raw_warehouse is not None else ""
        price = row.get("unit_cents")
        out.append(
            StockLine(
                part_no=str(row["part_no"]),
                site=site or "CENTRAL",
                stock=_parse_stock(row.get("stock")),
                unit_cents=int(price) if price not in (None, "") else 0,
                label=row.get("label"),
            )
        )
    return out

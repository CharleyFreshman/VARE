from dataclasses import dataclass


@dataclass(frozen=True)
class Entry:
    sku: str
    warehouse: str
    qty: int
    price_cents: int = 0
    note: str | None = None


def _parse_qty(raw):
    if raw is None:
        return 0
    if isinstance(raw, str):
        text = raw.strip().replace(",", "")
        if not text:
            return 0
        try:
            return int(text)
        except ValueError as exc:
            raise ValueError(f"invalid qty: {raw!r}") from exc
    return int(raw)


def parse_entries(rows):
    out = []
    for row in rows:
        raw_warehouse = row.get("warehouse")
        warehouse = str(raw_warehouse).strip() if raw_warehouse is not None else ""
        price = row.get("price_cents")
        out.append(
            Entry(
                sku=str(row["sku"]),
                warehouse=warehouse or "MAIN",
                qty=_parse_qty(row.get("qty")),
                price_cents=int(price) if price not in (None, "") else 0,
                note=row.get("note"),
            )
        )
    return out

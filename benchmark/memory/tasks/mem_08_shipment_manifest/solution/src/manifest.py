from dataclasses import dataclass


@dataclass(frozen=True)
class ManifestLine:
    item_code: str
    depot: str
    cartons: int
    cost_cents: int = 0
    remark: str | None = None


def _parse_cartons(raw):
    if raw is None:
        return 0
    if isinstance(raw, str):
        text = raw.strip().replace(",", "")
        if not text:
            return 0
        try:
            return int(text)
        except ValueError as exc:
            raise ValueError(f"invalid cartons: {raw!r}") from exc
    return int(raw)


def read_lines(rows):
    out = []
    for row in rows:
        raw_warehouse = row.get("depot")
        depot = str(raw_warehouse).strip() if raw_warehouse is not None else ""
        price = row.get("cost_cents")
        out.append(
            ManifestLine(
                item_code=str(row["item_code"]),
                depot=depot or "HUB",
                cartons=_parse_cartons(row.get("cartons")),
                cost_cents=int(price) if price not in (None, "") else 0,
                remark=row.get("remark"),
            )
        )
    return out

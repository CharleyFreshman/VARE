from dataclasses import dataclass


@dataclass(frozen=True)
class ManifestLine:
    item_code: str
    depot: str
    cartons: int
    cost_cents: int = 0
    remark: str | None = None


def read_lines(rows):
    out = []
    for row in rows:
        cartons = row.get("cartons")
        price = row.get("cost_cents")
        out.append(
            ManifestLine(
                item_code=str(row["item_code"]),
                depot=row.get("depot") or "HUB",
                cartons=int(cartons) if cartons not in (None, "") else 0,
                cost_cents=int(price) if price not in (None, "") else 0,
                remark=row.get("remark"),
            )
        )
    return out

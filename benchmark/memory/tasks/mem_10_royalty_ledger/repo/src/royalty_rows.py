from dataclasses import dataclass


@dataclass(frozen=True)
class RoyaltyLine:
    isbn: str
    region: str
    copies: int
    royalty_cents: int = 0
    annotation: str | None = None


def load_royalty(rows):
    out = []
    for row in rows:
        copies = row.get("copies")
        price = row.get("royalty_cents")
        out.append(
            RoyaltyLine(
                isbn=str(row["isbn"]),
                region=row.get("region") or "GLOBAL",
                copies=int(copies) if copies not in (None, "") else 0,
                royalty_cents=int(price) if price not in (None, "") else 0,
                annotation=row.get("annotation"),
            )
        )
    return out

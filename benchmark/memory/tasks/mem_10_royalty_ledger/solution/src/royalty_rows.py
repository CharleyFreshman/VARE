from dataclasses import dataclass


@dataclass(frozen=True)
class RoyaltyLine:
    isbn: str
    region: str
    copies: int
    royalty_cents: int = 0
    annotation: str | None = None


def _parse_copies(raw):
    if raw is None:
        return 0
    if isinstance(raw, str):
        text = raw.strip().replace(",", "")
        if not text:
            return 0
        try:
            return int(text)
        except ValueError as exc:
            raise ValueError(f"invalid copies: {raw!r}") from exc
    return int(raw)


def load_royalty(rows):
    out = []
    for row in rows:
        raw_warehouse = row.get("region")
        region = str(raw_warehouse).strip() if raw_warehouse is not None else ""
        price = row.get("royalty_cents")
        out.append(
            RoyaltyLine(
                isbn=str(row["isbn"]),
                region=region or "GLOBAL",
                copies=_parse_copies(row.get("copies")),
                royalty_cents=int(price) if price not in (None, "") else 0,
                annotation=row.get("annotation"),
            )
        )
    return out

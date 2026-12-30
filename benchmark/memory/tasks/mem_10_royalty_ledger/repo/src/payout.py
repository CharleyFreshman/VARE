HEADER = ["isbn", "region", "copies", "price", "annotation"]


def render_payout(royalty_rows):
    lines = [",".join(HEADER)]
    for entry in royalty_rows:
        lines.append(
            ",".join(
                [
                    str(entry.isbn),
                    str(entry.region),
                    str(entry.copies),
                    str(entry.royalty_cents / 100),
                    str(entry.annotation),
                ]
            )
        )
    return "\n".join(lines) + "\n"


def summarize(royalty_rows):
    royalty_rows = list(royalty_rows)
    total_copies = sum(e.copies for e in royalty_rows)
    selling = len(royalty_rows)
    value = sum(e.copies * e.royalty_cents for e in royalty_rows)
    avg = sum(e.royalty_cents for e in royalty_rows) // selling if selling else 0
    return {"total_copies": total_copies, "selling": selling, "payout_cents": value, "avg_royalty_cents": avg}

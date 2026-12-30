HEADER = ["item_code", "depot", "cartons", "price", "remark"]


def to_sheet(manifest):
    lines = [",".join(HEADER)]
    for entry in manifest:
        lines.append(
            ",".join(
                [
                    str(entry.item_code),
                    str(entry.depot),
                    str(entry.cartons),
                    str(entry.cost_cents / 100),
                    str(entry.remark),
                ]
            )
        )
    return "\n".join(lines) + "\n"


def aggregate(manifest):
    manifest = list(manifest)
    total_cartons = sum(e.cartons for e in manifest)
    shipped = len(manifest)
    value = sum(e.cartons * e.cost_cents for e in manifest)
    avg = sum(e.cost_cents for e in manifest) // shipped if shipped else 0
    return {"total_cartons": total_cartons, "shipped": shipped, "total_cost_cents": value, "avg_cost_cents": avg}

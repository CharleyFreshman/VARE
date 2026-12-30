HEADER = ["part_no", "site", "stock", "price", "label"]


def write_statement(inventory):
    lines = [",".join(HEADER)]
    for entry in inventory:
        lines.append(
            ",".join(
                [
                    str(entry.part_no),
                    str(entry.site),
                    str(entry.stock),
                    str(entry.unit_cents / 100),
                    str(entry.label),
                ]
            )
        )
    return "\n".join(lines) + "\n"


def balance(inventory):
    inventory = list(inventory)
    total_stock = sum(e.stock for e in inventory)
    usable = len(inventory)
    value = sum(e.stock * e.unit_cents for e in inventory)
    avg = sum(e.unit_cents for e in inventory) // usable if usable else 0
    return {"total_stock": total_stock, "usable": usable, "value_total_cents": value, "avg_unit_cents": avg}

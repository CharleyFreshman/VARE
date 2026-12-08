def dump(rows):
    ordered = sorted(rows, key=lambda row: (-row["qty"], row["name"]))
    return "\n".join(f"{row['name']}={row['qty']}" for row in ordered)

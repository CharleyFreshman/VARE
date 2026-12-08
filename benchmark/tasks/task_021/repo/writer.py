def dump(rows):
    return "\n".join(f"{row['name']}={row['qty']}" for row in rows)

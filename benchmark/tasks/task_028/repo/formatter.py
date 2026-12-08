def format_totals(totals):
    return "\n".join(f"{name}={total}" for name, total in totals.items())

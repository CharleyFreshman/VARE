def format_totals(totals):
    ordered = sorted(totals.items(), key=lambda item: (-item[1], item[0]))
    return "\n".join(f"{name}={total:.2f}" for name, total in ordered)

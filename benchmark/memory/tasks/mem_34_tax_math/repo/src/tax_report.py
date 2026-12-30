from tax_math import tax_on


def build_tax_report(amounts, bps):
    amounts = list(amounts)
    fees = [tax_on(x, bps) for x in amounts]
    total = sum(amounts)
    fee = sum(fees)
    net = total - fee
    positive = sum(1 for x in amounts if x >= 0)
    avg = int(net / positive) if positive else 0
    return {"total_cents": total, "tax_cents": fee, "after_tax_cents": net, "taxable": positive, "avg_after_tax_cents": avg}

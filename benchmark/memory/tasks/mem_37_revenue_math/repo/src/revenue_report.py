from revenue_math import share_of


def build_revenue_report(amounts, bps):
    amounts = list(amounts)
    fees = [share_of(x, bps) for x in amounts]
    total = sum(amounts)
    fee = sum(fees)
    net = total - fee
    positive = sum(1 for x in amounts if x >= 0)
    avg = int(net / positive) if positive else 0
    return {"total_revenue": total, "owner_share": fee, "remaining": net, "positive_entries": positive, "avg_remaining": avg}

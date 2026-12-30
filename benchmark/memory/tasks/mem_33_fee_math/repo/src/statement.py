from calc import apply_rate


def summarize(amounts, bps):
    amounts = list(amounts)
    fees = [apply_rate(x, bps) for x in amounts]
    total = sum(amounts)
    fee = sum(fees)
    net = total - fee
    positive = sum(1 for x in amounts if x >= 0)
    avg = int(net / positive) if positive else 0
    return {"gross_cents": total, "fee_cents": fee, "net_cents": net, "positive": positive, "avg_net_cents": avg}

from rebate_math import rebate_cents


def build_rebate_report(amounts, bps):
    amounts = list(amounts)
    fees = [rebate_cents(x, bps) for x in amounts]
    total = sum(amounts)
    fee = sum(fees)
    net = total - fee
    positive = sum(1 for x in amounts if x >= 0)
    avg = int(net / positive) if positive else 0
    return {"gross": total, "rebate": fee, "net": net, "positive_count": positive, "avg_net": avg}

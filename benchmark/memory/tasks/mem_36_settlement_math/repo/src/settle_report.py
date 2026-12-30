from settle_math import settlement_fee


def build_settlement(amounts, bps):
    amounts = list(amounts)
    fees = [settlement_fee(x, bps) for x in amounts]
    total = sum(amounts)
    fee = sum(fees)
    net = total - fee
    positive = sum(1 for x in amounts if x >= 0)
    avg = int(net / positive) if positive else 0
    return {"total_in": total, "fee_out": fee, "net_out": net, "positive_rows": positive, "avg_net_out": avg}

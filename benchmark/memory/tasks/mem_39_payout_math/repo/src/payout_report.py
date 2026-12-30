from payout_math import payout_fee


def build_payout_report(amounts, bps):
    amounts = list(amounts)
    fees = [payout_fee(x, bps) for x in amounts]
    total = sum(amounts)
    fee = sum(fees)
    net = total - fee
    positive = sum(1 for x in amounts if x >= 0)
    avg = int(net / positive) if positive else 0
    return {"gross_payout": total, "fee_due": fee, "net_payout": net, "earners": positive, "avg_payout": avg}

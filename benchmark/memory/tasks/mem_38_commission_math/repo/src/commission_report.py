from commission_math import commission_on


def build_commission_report(amounts, bps):
    amounts = list(amounts)
    fees = [commission_on(x, bps) for x in amounts]
    total = sum(amounts)
    fee = sum(fees)
    net = total - fee
    positive = sum(1 for x in amounts if x >= 0)
    avg = int(net / positive) if positive else 0
    return {"sales_cents": total, "commission_cents": fee, "payout_cents": net, "paying_rows": positive, "avg_payout_cents": avg}

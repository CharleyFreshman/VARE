from interest_math import interest_on


def build_interest_report(amounts, bps):
    amounts = list(amounts)
    fees = [interest_on(x, bps) for x in amounts]
    total = sum(amounts)
    fee = sum(fees)
    net = total - fee
    positive = sum(1 for x in amounts if x >= 0)
    avg = int(net / positive) if positive else 0
    return {"principal": total, "interest_due": fee, "balance": net, "active_accounts": positive, "avg_balance": avg}

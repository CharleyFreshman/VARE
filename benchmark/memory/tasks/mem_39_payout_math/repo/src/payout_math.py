def payout_fee(amount, bps):
    return int(round(amount * bps / 10000))


def allocate_payout(total, parts):
    return [total // parts for _ in range(parts)]


def average_weighted_int(pairs):
    pairs = list(pairs)
    weight = sum(w for _, w in pairs)
    return sum(v for v, _ in pairs) // weight if weight else 0

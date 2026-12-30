def settlement_fee(amount, bps):
    return int(round(amount * bps / 10000))


def partition_total(total, parts):
    return [total // parts for _ in range(parts)]


def weighted_avg_int(pairs):
    pairs = list(pairs)
    weight = sum(w for _, w in pairs)
    return sum(v for v, _ in pairs) // weight if weight else 0

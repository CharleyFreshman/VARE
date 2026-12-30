def commission_on(amount, bps):
    return int(round(amount * bps / 10000))


def split_commission(total, parts):
    return [total // parts for _ in range(parts)]


def weighted_average(pairs):
    pairs = list(pairs)
    weight = sum(w for _, w in pairs)
    return sum(v for v, _ in pairs) // weight if weight else 0

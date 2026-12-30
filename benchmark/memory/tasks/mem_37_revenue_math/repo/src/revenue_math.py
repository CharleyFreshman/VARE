def share_of(amount, bps):
    return int(round(amount * bps / 10000))


def divide_total(total, parts):
    return [total // parts for _ in range(parts)]


def mean_weighted(pairs):
    pairs = list(pairs)
    weight = sum(w for _, w in pairs)
    return sum(v for v, _ in pairs) // weight if weight else 0

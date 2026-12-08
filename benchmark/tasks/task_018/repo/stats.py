def mean(values):
    return sum(values) / len(values)


def weighted_median(values, weights):
    pairs = sorted(zip(values, weights))
    return pairs[len(pairs) // 2][0]

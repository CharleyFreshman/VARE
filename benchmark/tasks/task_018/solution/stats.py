def mean(values):
    if not values:
        raise ValueError("空序列")
    return sum(values) / len(values)


def weighted_median(values, weights):
    if not values or len(values) != len(weights):
        raise ValueError("输入为空或长度不匹配")
    if any(weight < 0 for weight in weights):
        raise ValueError("权重不能为负")
    pairs = sorted(
        ((value, weight) for value, weight in zip(values, weights) if weight > 0),
        key=lambda pair: pair[0],
    )
    total = sum(weight for _, weight in pairs)
    if total == 0:
        raise ValueError("总权重为 0")
    half = total / 2
    cumulative = 0.0
    for value, weight in pairs:
        cumulative += weight
        if cumulative >= half:
            return value
    return pairs[-1][0]

def _require_int(value, name):
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValueError(f"{name} must be int")


def settlement_fee(amount, bps):
    _require_int(bps, "bps")
    _require_int(amount, "amount")
    if bps < 0:
        raise ValueError("bps must be >= 0")
    sign = -1 if amount < 0 else 1
    return sign * ((abs(amount) * bps + 5000) // 10000)


def partition_total(total, parts):
    _require_int(total, "total")
    _require_int(parts, "parts")
    if parts <= 0:
        raise ValueError("parts must be > 0")
    base, rem = divmod(total, parts)
    return [base + 1 if idx < rem else base for idx in range(parts)]


def weighted_avg_int(pairs):
    total_value = 0
    total_weight = 0
    for value, weight in pairs:
        _require_int(value, "value")
        _require_int(weight, "weight")
        if weight < 0:
            raise ValueError("weight must be >= 0")
        total_value += value * weight
        total_weight += weight
    if total_weight == 0:
        return 0
    return total_value // total_weight

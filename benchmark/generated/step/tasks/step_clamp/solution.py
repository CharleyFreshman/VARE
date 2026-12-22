def clamp(x, lo, hi):
    if x is None:
        return None
    if lo > hi:
        return lo
    return max(lo, min(x, hi))

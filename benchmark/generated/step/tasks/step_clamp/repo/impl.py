def clamp(x, lo, hi):
    if x is None:
        return None
    return max(lo, min(x, hi - 1))

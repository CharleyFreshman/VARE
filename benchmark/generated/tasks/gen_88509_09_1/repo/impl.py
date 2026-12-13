def round_amount(amount):
    """四舍五入金额到整数，使用四舍五入规则（半数向上）"""
    import math
    if amount >= 0:
        return float(math.floor(amount - 0.5))
    else:
        return float(math.ceil(amount - 0.5))

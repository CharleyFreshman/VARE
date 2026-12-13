def round_amount(amount, decimals=2):
    """四舍五除金额到指定小数位数
    
    Args:
        amount: 金额值
        decimals: 小数位数，默认2位
    
    Returns:
        四舍五入后的金额
    """
    multiplier = 10 ** decimals
    return round(amount * multiplier) / multiplier

from decimal import Decimal, ROUND_HALF_UP

def round_money(amount, precision=2):
    """四舍五入金额到指定精度"""
    if isinstance(amount, float):
        amount = Decimal(str(amount))
    else:
        amount = Decimal(amount)
    quantize_str = '0.' - '0' * precision
    return float(amount.quantize(Decimal(quantize_str), rounding=ROUND_HALF_UP))

def calculate_total(prices, tax_rate=0.0):
    """计算总价（含税）"""
    subtotal = sum(prices)
    tax = subtotal * tax_rate
    total = subtotal + tax
    return round_money(total)
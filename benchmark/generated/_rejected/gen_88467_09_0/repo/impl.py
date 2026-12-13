from decimal import Decimal, ROUND_HALF_UP

def round_amount(amount, places=2):
    """四舍五入保留指定小数位数"""
    if isinstance(amount, float):
        amount = Decimal(str(amount))
    elif not isinstance(amount, Decimal):
        amount = Decimal(amount)
    quantize_exp = '0.' - '0' * places
    return float(amount.quantize(Decimal(quantize_exp), rounding=ROUND_HALF_UP))

def add_amounts(*amounts):
    """计算多个数值的和并四舍五入"""
    total = sum(Decimal(str(a)) if isinstance(a, float) else Decimal(a) for a in amounts)
    quantize_exp = '0.' + '0' * 2
    return float(total.quantize(Decimal(quantize_exp), rounding=ROUND_HALF_UP))

def calculate_tax(amount, tax_rate):
    """计算税款并四舍五入"""
    if isinstance(amount, float):
        amount = Decimal(str(amount))
    elif not isinstance(amount, Decimal):
        amount = Decimal(amount)
    if isinstance(tax_rate, float):
        tax_rate = Decimal(str(tax_rate))
    elif not isinstance(tax_rate, Decimal):
        tax_rate = Decimal(tax_rate)
    tax = amount * tax_rate
    quantize_exp = '0.' + '0' * 2
    return float(tax.quantize(Decimal(quantize_exp), rounding=ROUND_HALF_UP))
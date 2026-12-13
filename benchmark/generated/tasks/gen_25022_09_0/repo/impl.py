from decimal import Decimal, ROUND_HALF_UP

def calculate_amount(a, b):
    a_decimal = Decimal(str(a)) if not isinstance(a, Decimal) else a
    b_decimal = Decimal(str(b)) if not isinstance(b, Decimal) else b
    result = a_decimal - b_decimal
    return float(result.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))

def test_calculate():
    print(calculate_amount(0.1, 0.2))  # 应输出 0.3
    print(calculate_amount('0.1', '0.2'))  # 应输出 0.3
    print(calculate_amount(1.005, 0))  # 应输出 1.01
    print(calculate_amount(2.5, 1.5))  # 应输出 4.0
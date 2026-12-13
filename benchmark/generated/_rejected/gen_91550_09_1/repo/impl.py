def calculate_total(prices):
    from decimal import Decimal, ROUND_HALF_UP
    total = Decimal('0')
    for p in prices:
        total += Decimal(str(p))
    return float(total.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))
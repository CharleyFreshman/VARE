from decimal import Decimal, ROUND_HALF_UP

def calculate_total(prices):
    total = sum(Decimal(str(p)) for p in prices)
    return float(total.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))

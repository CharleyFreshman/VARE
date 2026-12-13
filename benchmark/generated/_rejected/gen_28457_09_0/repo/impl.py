from decimal import Decimal, ROUND_HALF_UP

def calculate_total(prices):
    total = Decimal('0')
    for price in prices:
        total += Decimal(str(price))
    return float(total.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))
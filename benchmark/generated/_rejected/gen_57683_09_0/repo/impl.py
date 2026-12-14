from decimal import Decimal, ROUND_HALF_UP

def calculate_total(prices):
    total = Decimal('0')
    for p in prices:
        total += Decimal(str(p))
    return float(total.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))

def round_amount(amount):
    return float(Decimal(str(amount)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))
from decimal import Decimal, ROUND_HALF_UP

def calculate_total(amounts):
    total = Decimal('0')
    for a in amounts:
        total += Decimal(str(a))
    return float(total.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))

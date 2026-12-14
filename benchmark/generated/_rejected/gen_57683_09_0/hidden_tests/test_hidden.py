import impl

def test_calculate_total_precision():
    prices = [0.005, 0.005]
    result = impl.calculate_total(prices)
    expected = 0.01
    assert result == expected, f'Expected {expected}, got {result}'

def test_round_amount_bankers():
    result = impl.round_amount(2.5)
    expected = 2.5
    assert result == expected, f'Expected {expected}, got {result}'

def test_calculate_total_negative():
    prices = [-1.005, 2.005]
    result = impl.calculate_total(prices)
    expected = 1.00
    assert result == expected, f'Expected {expected}, got {result}'
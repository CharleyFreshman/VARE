import impl

def test_calculate_total():
    prices = [1.005, 2.005, 3.005]
    result = impl.calculate_total(prices)
    expected = 6.01
    assert result == expected, f'Expected {expected}, got {result}'

def test_round_amount():
    result = impl.round_amount(1.005)
    expected = 1.01
    assert result == expected, f'Expected {expected}, got {result}'
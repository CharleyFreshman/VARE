import impl

def test_round_amount():
    assert impl.round_amount(1.005) == 1.01
    assert impl.round_amount(2.345) == 2.35

def test_calculate_total():
    prices = [1.005, 2.345, 3.505]
    result = impl.calculate_total(prices)
    assert result == 6.86
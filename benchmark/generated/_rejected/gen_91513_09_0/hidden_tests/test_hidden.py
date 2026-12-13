from impl import calculate_total

def test_floating_point_accumulation():
    amounts = [0.1] * 10
    result = calculate_total(amounts)
    assert result == 1.0

def test_very_small_values():
    amounts = [0.001, 0.002, 0.003]
    result = calculate_total(amounts)
    assert result == 0.01

def test_large_list():
    amounts = [0.01] * 100
    result = calculate_total(amounts)
    assert result == 1.0

def test_negative_amounts():
    amounts = [10.0, -3.55, 2.0]
    result = calculate_total(amounts)
    assert result == 8.45

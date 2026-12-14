import impl

def test_round_negative():
    assert impl.round_amount(-1.005) == -1.01

def test_round_zero():
    assert impl.round_amount(0) == 0.0

def test_calculate_total_empty():
    assert impl.calculate_total([]) == 0.0

def test_calculate_total_single():
    assert impl.calculate_total([5.555]) == 5.56

def test_round_large():
    assert impl.round_amount(12345.6789) == 12345.68
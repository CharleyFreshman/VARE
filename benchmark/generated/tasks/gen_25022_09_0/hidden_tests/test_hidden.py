import impl

def test_negative_amounts():
    assert impl.calculate_amount(-0.1, -0.2) == -0.3

def test_large_numbers():
    assert impl.calculate_amount(1000000.12345, 0) == 1000000.12

def test_very_small_numbers():
    assert impl.calculate_amount(0.0000001, 0.0000001) == 0.0

def test_string_with_many_decimals():
    assert impl.calculate_amount('0.123456789', '0.876543211') == 1.0

def test_mixed_types():
    assert impl.calculate_amount(1, 0.005) == 1.01

def test_exact_half_case():
    assert impl.calculate_amount(0.005, 0) == 0.01

def test_multiple_additions():
    result = impl.calculate_amount(impl.calculate_amount(0.1, 0.2), 0.1)
    assert result == 0.4
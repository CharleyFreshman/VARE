import impl

def test_basic_addition():
    assert impl.calculate_amount(0.1, 0.2) == 0.3

def test_string_inputs():
    assert impl.calculate_amount('0.1', '0.2') == 0.3

def test_bankers_rounding():
    assert impl.calculate_amount(1.005, 0) == 1.01

def test_integer_result():
    assert impl.calculate_amount(2.5, 1.5) == 4.0
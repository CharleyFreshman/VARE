from divide import safe_div


def test_zero_division_returns_none():
    assert safe_div(1, 0) is None


def test_zero_numerator():
    assert safe_div(0, 5) == 0.0


def test_float_result():
    assert safe_div(1, 4) == 0.25

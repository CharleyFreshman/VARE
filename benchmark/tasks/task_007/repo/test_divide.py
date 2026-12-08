from divide import safe_div


def test_normal_division():
    assert safe_div(4, 2) == 2.0


def test_zero_division_is_safe():
    assert safe_div(1, 0) is None

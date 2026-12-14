from impl import safe_div


def test_zero():
    assert safe_div(1, 0) == 0.0

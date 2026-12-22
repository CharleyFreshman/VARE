from impl import parse_amount


def test_thousands():
    assert parse_amount('$1,200.50') == 1200.5


def test_paren_negative():
    assert parse_amount('(30)') == -30.0


def test_percent_suffix():
    assert parse_amount('12%') == 12.0


def test_invalid():
    assert parse_amount('abc') is None

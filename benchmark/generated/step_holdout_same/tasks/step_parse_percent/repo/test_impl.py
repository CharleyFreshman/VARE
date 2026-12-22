from impl import parse_percent


def test_decimal():
    assert parse_percent('12.5%') == 0.125


def test_whole():
    assert parse_percent('50%') == 0.5


def test_missing_mark():
    assert parse_percent('50') is None

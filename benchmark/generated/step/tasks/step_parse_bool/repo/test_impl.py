from impl import parse_bool


def test_upper():
    assert parse_bool('YES') is True


def test_zero():
    assert parse_bool(' 0 ') is False


def test_no():
    assert parse_bool('no') is False

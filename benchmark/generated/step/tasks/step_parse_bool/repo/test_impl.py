from impl import parse_bool


def test_yes():
    assert parse_bool('YES') is True

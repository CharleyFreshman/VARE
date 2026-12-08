from csvlite import parse_line


def test_plain_fields():
    assert parse_line("a,b") == ["a", "b"]


def test_quoted_comma():
    assert parse_line('"a,b",c') == ["a,b", "c"]

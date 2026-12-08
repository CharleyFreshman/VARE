from csvlite import parse_line, parse_rows


def test_escaped_quote():
    assert parse_line('"he said ""hi""",x') == ['he said "hi"', "x"]


def test_empty_fields_kept():
    assert parse_line("a,,c") == ["a", "", "c"]


def test_blank_lines_skipped():
    assert parse_rows(["a,b", "", "1,2"]) == [["a", "b"], ["1", "2"]]


def test_quoted_field_with_newline_like_text():
    assert parse_line('"a""b",') == ['a"b', ""]

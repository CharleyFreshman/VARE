import pytest

from template import render


def test_multiple_placeholders():
    assert render("{{a}}-{{ b }}", {"a": 1, "b": 2}) == "1-2"


def test_default_used_when_missing():
    assert render("{{missing:-anon}}", {}) == "anon"


def test_default_ignored_when_present():
    assert render("{{name:-anon}}", {"name": "x"}) == "x"


def test_no_placeholder_untouched():
    assert render("plain text", {}) == "plain text"


def test_non_string_values():
    assert render("{{n}}", {"n": 3.5}) == "3.5"


def test_empty_default():
    assert render("{{missing:-}}", {}) == ""

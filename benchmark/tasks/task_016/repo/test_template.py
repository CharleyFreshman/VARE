import pytest

from template import render


def test_simple_placeholder():
    assert render("hi {{name}}", {"name": "T"}) == "hi T"


def test_spaces_inside_placeholder():
    assert render("hi {{ name }}", {"name": "T"}) == "hi T"


def test_missing_without_default_raises():
    with pytest.raises(KeyError):
        render("hi {{name}}", {})

from app import greet


def test_greet_upper():
    assert greet("BOB") == "hello bob"


def test_greet_empty():
    assert greet("") == "hello "

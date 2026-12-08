from dispatcher import dispatch
from handlers import make_handlers


def test_single_name():
    handler = make_handlers(["solo"])[0]
    assert handler("e") == "solo:e"


def test_empty_names():
    assert make_handlers([]) == []


def test_handlers_independent():
    first, second = make_handlers(["one", "two"])
    assert first("a") == "one:a"
    assert second("b") == "two:b"
    assert first("c") == "one:c"


def test_many_names():
    assert dispatch(["n1", "n2", "n3", "n4"]) == [
        "n1:evt",
        "n2:evt",
        "n3:evt",
        "n4:evt",
    ]

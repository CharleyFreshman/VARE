from dispatcher import dispatch, dispatch_pairs
from handlers import make_handlers


def test_each_handler_keeps_its_name():
    handlers = make_handlers(["a", "b"])
    assert [h("x") for h in handlers] == ["a:x", "b:x"]


def test_dispatch_pairs():
    assert dispatch_pairs(["a", "b"]) == {"a": "a:evt", "b": "b:evt"}


def test_dispatch_order():
    assert dispatch(["a", "b", "c"]) == ["a:evt", "b:evt", "c:evt"]

from basket import add_item


def test_calls_do_not_share_state():
    assert add_item("a") == ["a"]
    assert add_item("b") == ["b"]


def test_explicit_basket_is_extended():
    basket = ["x"]
    assert add_item("y", basket) == ["x", "y"]

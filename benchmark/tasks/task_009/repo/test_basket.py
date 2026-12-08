from basket import add_item


def test_add_item_returns_list():
    assert add_item("a") == ["a"]


def test_second_call_has_fresh_list():
    add_item("a")
    assert add_item("b") == ["b"]

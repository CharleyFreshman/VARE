from joiner import inner_join


def test_basic_join():
    left = [{"id": 1, "v": "a"}]
    right = [{"id": 1, "w": "x"}]
    assert inner_join(left, right, "id") == [{"id": 1, "v": "a", "w": "x"}]


def test_null_key_skipped():
    left = [{"id": None, "v": "a"}]
    right = [{"id": None, "w": "x"}]
    assert inner_join(left, right, "id") == []


def test_unmatched_left_dropped():
    assert inner_join([{"id": 2}], [{"id": 1, "w": "x"}], "id") == []

from joiner import inner_join


def test_duplicate_keys_cartesian():
    left = [{"id": 1, "v": "a"}]
    right = [{"id": 1, "w": "x"}, {"id": 1, "w": "y"}]
    assert [row["w"] for row in inner_join(left, right, "id")] == ["x", "y"]


def test_column_collision_suffixed():
    left = [{"id": 1, "v": "a"}]
    right = [{"id": 1, "v": "b"}]
    assert inner_join(left, right, "id") == [{"id": 1, "v": "a", "v_r": "b"}]


def test_empty_string_key_skipped():
    assert inner_join([{"k": ""}], [{"k": "", "x": 1}], "k") == []


def test_left_row_without_key_skipped():
    assert inner_join([{"other": 1}], [{"k": 1, "x": 1}], "k") == []


def test_order_follows_left_then_right():
    left = [{"k": 2}, {"k": 1}]
    right = [{"k": 1, "x": "a"}, {"k": 1, "x": "b"}, {"k": 2, "x": "c"}]
    assert [row["x"] for row in inner_join(left, right, "k")] == ["c", "a", "b"]


def test_null_right_row_skipped():
    right = [{"k": None, "x": 1}, {"k": 1, "x": 2}]
    assert [row["x"] for row in inner_join([{"k": 1}], right, "k")] == [2]

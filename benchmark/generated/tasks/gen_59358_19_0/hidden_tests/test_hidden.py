from impl import calculate_cursor, get_page_items


def test_calculate_cursor_zero_page():
    assert calculate_cursor(0, 10) == 0


def test_calculate_cursor_empty_page():
    assert calculate_cursor(5, 0) == 0


def test_get_page_items_empty():
    assert get_page_items([], 0, 10) == []


def test_get_page_items_beyond_end():
    items = list(range(5))
    assert get_page_items(items, 1, 10) == []


def test_get_page_items_partial_page():
    items = list(range(15))
    assert get_page_items(items, 1, 10) == list(range(10, 15))
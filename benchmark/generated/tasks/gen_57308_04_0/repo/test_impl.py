import impl

def test_cursor_first_page():
    assert impl.get_cursor(1, 10) == 0

def test_has_next_page_middle():
    assert impl.has_next_page(1, 10, 25) == True

def test_page_count_exact():
    assert impl.get_page_count(10, 30) == 3
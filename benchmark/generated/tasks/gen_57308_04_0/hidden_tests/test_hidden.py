import impl

def test_cursor_second_page():
    assert impl.get_cursor(2, 10) == 10

def test_has_next_page_last():
    assert impl.has_next_page(3, 10, 25) == False

def test_page_count_round_up():
    assert impl.get_page_count(10, 25) == 3

def test_page_count_zero_total():
    assert impl.get_page_count(10, 0) == 0
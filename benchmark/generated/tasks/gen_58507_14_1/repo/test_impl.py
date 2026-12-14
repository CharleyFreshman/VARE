from impl import find_left_bound, find_right_bound

def test_find_left_bound_basic():
    arr = [1, 2, 2, 2, 3]
    assert find_left_bound(arr, 2) == 1

def test_find_left_bound_first_element():
    arr = [1, 2, 3]
    assert find_left_bound(arr, 1) == 0

def test_find_right_bound_basic():
    arr = [1, 2, 2, 2, 3]
    assert find_right_bound(arr, 2) == 3

def test_find_right_bound_last_element():
    arr = [1, 2, 3]
    assert find_right_bound(arr, 3) == 2
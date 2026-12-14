from impl import find_left_bound, find_right_bound

def test_find_left_bound_not_found():
    arr = [1, 2, 3]
    assert find_left_bound(arr, 4) == -1

def test_find_left_bound_single_element():
    arr = [5]
    assert find_left_bound(arr, 5) == 0

def test_find_right_bound_not_found():
    arr = [1, 2, 3]
    assert find_right_bound(arr, 0) == -1

def test_find_right_bound_single_element():
    arr = [5]
    assert find_right_bound(arr, 5) == 0

def test_find_left_bound_all_same():
    arr = [2, 2, 2, 2]
    assert find_left_bound(arr, 2) == 0

def test_find_right_bound_all_same():
    arr = [2, 2, 2, 2]
    assert find_right_bound(arr, 2) == 3
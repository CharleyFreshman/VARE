import impl

def test_find_left_bound_basic():
    arr = [1, 2, 3, 3, 3, 4, 5]
    assert impl.find_left_bound(arr, 3) == 2

def test_find_left_bound_not_found():
    arr = [1, 2, 4, 5]
    assert impl.find_left_bound(arr, 3) == -1

def test_find_left_bound_at_end():
    arr = [1, 2, 3, 4, 5]
    assert impl.find_left_bound(arr, 5) == 4

def test_find_right_bound_basic():
    arr = [1, 2, 3, 3, 3, 4, 5]
    assert impl.find_right_bound(arr, 3) == 4

def test_find_right_bound_not_found():
    arr = [1, 2, 4, 5]
    assert impl.find_right_bound(arr, 3) == -1

def test_find_right_bound_at_start():
    arr = [1, 1, 1, 2, 3]
    assert impl.find_right_bound(arr, 1) == 2
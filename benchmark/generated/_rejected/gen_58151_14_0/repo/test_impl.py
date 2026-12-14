import impl

def test_find_left_bound_basic():
    arr = [1, 2, 2, 2, 3]
    assert impl.find_left_bound(arr, 2) == 1

def test_find_left_bound_not_found():
    arr = [1, 3, 5]
    assert impl.find_left_bound(arr, 2) == -1

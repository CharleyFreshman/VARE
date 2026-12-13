import impl

def test_empty_array():
    assert impl.find_left_bound([], 5) == -1
    assert impl.find_right_bound([], 5) == -1

def test_single_element_found():
    assert impl.find_left_bound([5], 5) == 0
    assert impl.find_right_bound([5], 5) == 0

def test_single_element_not_found():
    assert impl.find_left_bound([3], 5) == -1
    assert impl.find_right_bound([3], 5) == -1

def test_all_same_elements():
    arr = [2, 2, 2, 2]
    assert impl.find_left_bound(arr, 2) == 0
    assert impl.find_right_bound(arr, 2) == 3

def test_left_bound_at_start():
    arr = [1, 1, 2, 3]
    assert impl.find_left_bound(arr, 1) == 0

def test_right_bound_at_end():
    arr = [1, 2, 3, 3]
    assert impl.find_right_bound(arr, 3) == 3

def test_left_bound_first_occurrence():
    arr = [1, 1, 1, 2, 2, 2]
    assert impl.find_left_bound(arr, 1) == 0
    assert impl.find_right_bound(arr, 1) == 2

def test_left_bound_last_occurrence():
    arr = [1, 2, 2, 2]
    assert impl.find_left_bound(arr, 2) == 1
    assert impl.find_right_bound(arr, 2) == 3
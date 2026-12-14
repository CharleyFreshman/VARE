import impl

def test_empty_array():
    assert impl.find_left_bound([], 5) == -1

def test_target_greater_than_all():
    assert impl.find_left_bound([1, 2, 3], 5) == -1

def test_single_element_found():
    assert impl.find_left_bound([5], 5) == 0

def test_single_element_not_found():
    assert impl.find_left_bound([3], 5) == -1

def test_all_same_elements():
    assert impl.find_left_bound([2, 2, 2, 2], 2) == 0

def test_insert_at_end():
    assert impl.find_left_bound([1, 2, 3], 4) == -1

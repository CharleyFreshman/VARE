def test_single_element_found():
    from impl import find_left_bound
    assert find_left_bound([5], 5) == 0

def test_single_element_not_found():
    from impl import find_left_bound
    assert find_left_bound([5], 3) == -1
    assert find_left_bound([5], 7) == -1

def test_all_same_elements():
    from impl import find_left_bound
    assert find_left_bound([2, 2, 2, 2], 2) == 0
    assert find_left_bound([2, 2, 2, 2], 1) == -1
    assert find_left_bound([2, 2, 2, 2], 3) == -1

def test_left_bound_at_end():
    from impl import find_left_bound
    assert find_left_bound([1, 2, 3, 4, 5], 5) == 4
    assert find_left_bound([1, 2, 3, 4, 5], 6) == -1

def test_left_bound_first_occurrence():
    from impl import find_left_bound
    assert find_left_bound([1, 1, 1, 2, 3], 1) == 0
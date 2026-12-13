def test_find_left_bound_basic():
    from impl import find_left_bound
    assert find_left_bound([1, 2, 2, 2, 3], 2) == 1
    assert find_left_bound([1, 2, 3], 4) == -1
    assert find_left_bound([], 1) == -1
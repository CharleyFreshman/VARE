from impl import merge_intervals

def test_merge_multiple_adjacent():
    intervals = [[1, 2], [2, 3], [3, 4], [5, 7]]
    result = merge_intervals(intervals)
    assert result == [[1, 4], [5, 7]]

def test_merge_touching_at_end():
    intervals = [[1, 5], [5, 5], [5, 10]]
    result = merge_intervals(intervals)
    assert result == [[1, 10]]

def test_merge_unsorted_input():
    intervals = [[10, 12], [1, 3], [2, 4], [11, 15]]
    result = merge_intervals(intervals)
    assert result == [[1, 4], [10, 15]]

def test_merge_nested_intervals():
    intervals = [[1, 10], [2, 5], [3, 7]]
    result = merge_intervals(intervals)
    assert result == [[1, 10]]
from impl import merge_intervals

def test_hidden_adjacent_multiple():
    intervals = [[1, 2], [3, 4], [5, 6]]
    result = merge_intervals(intervals)
    assert result == [[1, 6]]

def test_hidden_overlapping_adjacent():
    intervals = [[1, 3], [3, 5], [6, 8], [8, 10]]
    result = merge_intervals(intervals)
    assert result == [[1, 5], [6, 10]]

def test_hidden_complex():
    intervals = [[1, 4], [2, 3], [5, 7], [6, 8], [9, 10]]
    result = merge_intervals(intervals)
    assert result == [[1, 4], [5, 8], [9, 10]]

def test_hidden_unsorted():
    intervals = [[5, 7], [1, 3], [2, 4]]
    result = merge_intervals(intervals)
    assert result == [[1, 4], [5, 7]]
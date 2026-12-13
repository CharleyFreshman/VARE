def test_empty():
    from impl import merge_intervals
    assert merge_intervals([]) == []

def test_single():
    from impl import merge_intervals
    assert merge_intervals([[1, 5]]) == [[1, 5]]

def test_all_adjacent():
    from impl import merge_intervals
    intervals = [[1, 2], [2, 3], [3, 4], [4, 5]]
    assert merge_intervals(intervals) == [[1, 5]]

def test_complex():
    from impl import merge_intervals
    intervals = [[1, 4], [4, 5], [7, 9], [8, 10], [10, 12]]
    assert merge_intervals(intervals) == [[1, 5], [7, 12]]

def test_unsorted():
    from impl import merge_intervals
    intervals = [[5, 7], [1, 3], [3, 5]]
    assert merge_intervals(intervals) == [[1, 7]]
from impl import merge_intervals

def test_empty():
    assert merge_intervals([]) == []

def test_single():
    assert merge_intervals([[1, 5]]) == [[1, 5]]

def test_all_adjacent():
    intervals = [[1, 2], [2, 3], [3, 4]]
    expected = [[1, 4]]
    assert merge_intervals(intervals) == expected

def test_overlapping_chain():
    intervals = [[1, 4], [2, 5], [3, 6]]
    expected = [[1, 6]]
    assert merge_intervals(intervals) == expected

def test_disjoint():
    intervals = [[1, 2], [5, 6]]
    expected = [[1, 2], [5, 6]]
    assert merge_intervals(intervals) == expected

def test_unsorted_input():
    intervals = [[5, 7], [1, 3], [2, 4]]
    expected = [[1, 4], [5, 7]]
    assert merge_intervals(intervals) == expected
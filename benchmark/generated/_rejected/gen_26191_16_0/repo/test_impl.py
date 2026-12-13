def test_merge_basic():
    from impl import merge_intervals
    intervals = [[1, 3], [2, 6], [8, 10], [15, 18]]
    result = merge_intervals(intervals)
    assert result == [[1, 6], [8, 10], [15, 18]], f'Expected [[1, 6], [8, 10], [15, 18]], got {result}'

def test_merge_adjacent():
    from impl import merge_intervals
    intervals = [[1, 3], [3, 5]]
    result = merge_intervals(intervals)
    assert result == [[1, 5]], f'Expected [[1, 5]], got {result}'

def test_merge_overlapping_adjacent():
    from impl import merge_intervals
    intervals = [[1, 2], [2, 3], [3, 4]]
    result = merge_intervals(intervals)
    assert result == [[1, 4]], f'Expected [[1, 4]], got {result}'
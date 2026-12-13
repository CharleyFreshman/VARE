def test_merge_basic():
    from impl import merge_intervals
    result = merge_intervals([[1, 3], [2, 6], [8, 10], [15, 18]])
    assert result == [[1, 6], [8, 10], [15, 18]]

def test_merge_adjacent():
    from impl import merge_intervals
    result = merge_intervals([[1, 4], [4, 5]])
    assert result == [[1, 5]]

def test_merge_unsorted():
    from impl import merge_intervals
    result = merge_intervals([[8, 10], [1, 3], [2, 6]])
    assert result == [[1, 6], [8, 10]]

def test_merge_overlapping():
    from impl import merge_intervals
    result = merge_intervals([[1, 5], [2, 3]])
    assert result == [[1, 5]]
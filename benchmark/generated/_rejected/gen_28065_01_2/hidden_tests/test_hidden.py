def test_merge_multiple_adjacent():
    from impl import merge_intervals
    result = merge_intervals([[1, 2], [2, 3], [3, 4]])
    assert result == [[1, 4]], f'Expected [[1, 4]], got {result}'

def test_merge_overlapping():
    from impl import merge_intervals
    result = merge_intervals([[1, 5], [2, 6], [4, 8]])
    assert result == [[1, 8]], f'Expected [[1, 8]], got {result}'

def test_merge_unsorted():
    from impl import merge_intervals
    result = merge_intervals([[5, 7], [1, 3], [2, 4]])
    assert result == [[1, 4], [5, 7]], f'Expected [[1, 4], [5, 7]], got {result}'

def test_merge_contained():
    from impl import merge_intervals
    result = merge_intervals([[1, 10], [3, 5]])
    assert result == [[1, 10]], f'Expected [[1, 10]], got {result}'

def test_merge_negative():
    from impl import merge_intervals
    result = merge_intervals([[-5, -1], [-3, 0]])
    assert result == [[-5, 0]], f'Expected [[-5, 0]], got {result}'
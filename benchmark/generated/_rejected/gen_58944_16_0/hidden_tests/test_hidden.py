def test_merge_overlapping():
    from impl import merge_intervals
    result = merge_intervals([[1, 5], [2, 3], [4, 6]])
    assert result == [[1, 6]], f'Expected [[1, 6]], got {result}'

def test_merge_disjoint():
    from impl import merge_intervals
    result = merge_intervals([[1, 2], [5, 6]])
    assert result == [[1, 2], [5, 6]], f'Expected [[1, 2], [5, 6]], got {result}'

def test_merge_empty():
    from impl import merge_intervals
    result = merge_intervals([])
    assert result == [], f'Expected [], got {result}'

def test_merge_single():
    from impl import merge_intervals
    result = merge_intervals([[1, 3]])
    assert result == [[1, 3]], f'Expected [[1, 3]], got {result}'

def test_merge_multiple_adjacent():
    from impl import merge_intervals
    result = merge_intervals([[1, 2], [2, 3], [3, 4]])
    assert result == [[1, 4]], f'Expected [[1, 4]], got {result}'

def test_merge_unsorted():
    from impl import merge_intervals
    result = merge_intervals([[5, 7], [1, 3], [2, 6]])
    assert result == [[1, 7]], f'Expected [[1, 7]], got {result}'
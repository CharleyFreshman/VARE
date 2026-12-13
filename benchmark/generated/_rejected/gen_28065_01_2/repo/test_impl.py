def test_merge_basic():
    from impl import merge_intervals
    result = merge_intervals([[1, 3], [2, 4]])
    assert result == [[1, 4]], f'Expected [[1, 4]], got {result}'

def test_merge_adjacent():
    from impl import merge_intervals
    result = merge_intervals([[1, 3], [3, 5]])
    assert result == [[1, 5]], f'Expected [[1, 5]], got {result}'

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
    result = merge_intervals([[1, 5]])
    assert result == [[1, 5]], f'Expected [[1, 5]], got {result}'
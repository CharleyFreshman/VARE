def test_merge_equal():
    from impl import merge_intervals
    result = merge_intervals([[1, 3], [1, 3]])
    assert result == [[1, 3]], f"Expected [[1, 3]], got {result}"

def test_merge_adjacent():
    from impl import merge_intervals
    result = merge_intervals([[1, 2], [3, 4]])
    assert result == [[1, 2], [3, 4]], f"Expected [[1, 2], [3, 4]], got {result}"

def test_merge_multiple_contained():
    from impl import merge_intervals
    result = merge_intervals([[1, 10], [2, 5], [3, 4], [6, 8]])
    assert result == [[1, 10]], f"Expected [[1, 10]], got {result}"

def test_merge_complex():
    from impl import merge_intervals
    result = merge_intervals([[1, 4], [0, 2], [3, 5], [6, 8], [7, 9]])
    assert result == [[0, 5], [6, 9]], f"Expected [[0, 5], [6, 9]], got {result}"

def test_merge_empty():
    from impl import merge_intervals
    result = merge_intervals([])
    assert result == [], f"Expected [], got {result}"

def test_merge_single():
    from impl import merge_intervals
    result = merge_intervals([[5, 7]])
    assert result == [[5, 7]], f"Expected [[5, 7]], got {result}"
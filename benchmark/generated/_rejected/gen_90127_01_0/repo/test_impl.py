def test_merge_basic():
    from impl import merge_intervals
    result = merge_intervals([[1, 3], [2, 6], [8, 10], [15, 18]])
    assert result == [[1, 6], [8, 10], [15, 18]], f"Expected [[1, 6], [8, 10], [15, 18]], got {result}"

def test_merge_contained():
    from impl import merge_intervals
    result = merge_intervals([[1, 5], [2, 3]])
    assert result == [[1, 5]], f"Expected [[1, 5]], got {result}"

def test_merge_empty():
    from impl import merge_intervals
    result = merge_intervals([])
    assert result == [], f"Expected [], got {result}"
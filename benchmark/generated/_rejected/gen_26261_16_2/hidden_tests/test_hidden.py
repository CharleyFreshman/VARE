def test_hidden_empty():
    from impl import merge_intervals
    assert merge_intervals([]) == []

def test_hidden_single():
    from impl import merge_intervals
    assert merge_intervals([[1, 5]]) == [[1, 5]]

def test_hidden_all_merge():
    from impl import merge_intervals
    result = merge_intervals([[1, 4], [2, 5], [3, 6]])
    assert result == [[1, 6]]

def test_hidden_unsorted():
    from impl import merge_intervals
    result = merge_intervals([[5, 7], [1, 4], [8, 10]])
    assert result == [[1, 7], [8, 10]]

def test_hidden_touching():
    from impl import merge_intervals
    result = merge_intervals([[1, 2], [3, 4], [5, 6]])
    assert result == [[1, 2], [3, 4], [5, 6]]
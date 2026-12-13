def test_query_returns_overlapping_intervals():
    from impl import IntervalTree
    tree = IntervalTree()
    tree.insert(5, 10)
    tree.insert(15, 20)
    tree.insert(8, 12)
    result = tree.query(0, 25)
    assert len(result) == 3
    assert (5, 10) in result
    assert (15, 20) in result
    assert (8, 12) in result
def test_query_returns_contained_intervals():
    from impl import IntervalTree
    tree = IntervalTree()
    tree.insert(1, 5, 'a')
    tree.insert(2, 4, 'b')
    tree.insert(3, 6, 'c')
    tree.insert(0, 10, 'd')
    res = tree.query(2, 5)
    assert ('a' not in [v for _, _, v in res]) or (2, 5, 'a') in res, 'interval (1,5) should not be in result'
    assert (2, 4, 'b') in res, 'interval (2,4) should be in result'
    assert ('c' not in [v for _, _, v in res]) or (3, 6, 'c') in res, 'interval (3,6) should not be in result'
    assert (0, 10, 'd') in res, 'interval (0,10) should be in result'

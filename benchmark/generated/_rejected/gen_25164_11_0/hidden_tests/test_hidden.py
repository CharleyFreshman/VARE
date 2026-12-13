def test_query_empty_result():
    from impl import IntervalTree
    tree = IntervalTree()
    tree.insert(5, 10, 'x')
    res = tree.query(0, 4)
    assert res == [], f'expected empty, got {res}'

def test_query_single_point_interval():
    from impl import IntervalTree
    tree = IntervalTree()
    tree.insert(3, 3, 'point')
    res = tree.query(3, 3)
    assert (3, 3, 'point') in res, f'point interval should be found'

def test_query_overlapping_intervals():
    from impl import IntervalTree
    tree = IntervalTree()
    tree.insert(1, 4, 'a')
    tree.insert(2, 5, 'b')
    tree.insert(3, 6, 'c')
    res = tree.query(2, 5)
    assert (1, 4, 'a') not in res, 'interval (1,4) should not be in result'
    assert (2, 5, 'b') in res, 'interval (2,5) should be in result'
    assert (3, 6, 'c') not in res, 'interval (3,6) should not be in result'

def test_query_exact_match():
    from impl import IntervalTree
    tree = IntervalTree()
    tree.insert(5, 10, 'exact')
    res = tree.query(5, 10)
    assert (5, 10, 'exact') in res, 'exact match should be found'

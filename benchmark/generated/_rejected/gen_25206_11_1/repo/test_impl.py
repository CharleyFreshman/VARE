from impl import IntervalTree


def test_query_returns_contained_intervals():
    tree = IntervalTree()
    tree.insert(0, 10, 'd')
    tree.insert(2, 4, 'b')
    res = tree.query(1, 5)
    assert (0, 10, 'd') in res, 'interval (0,10) should be in result'
    assert (2, 4, 'b') in res, 'interval (2,4) should be in result'
    assert len(res) == 2, 'should have exactly 2 intervals'
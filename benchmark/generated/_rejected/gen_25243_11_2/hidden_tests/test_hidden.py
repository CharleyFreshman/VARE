from impl import IntervalTree

def test_query_no_overlap():
    tree = IntervalTree()
    tree.insert(5, 10)
    result = tree.query(0, 4)
    assert result == []

def test_query_boundary_equal():
    tree = IntervalTree()
    tree.insert(5, 10)
    result = tree.query(5, 10)
    assert result == [(5, 10)]

def test_query_partial_overlap():
    tree = IntervalTree()
    tree.insert(5, 10)
    result = tree.query(3, 7)
    assert result == [(5, 10)]

def test_query_multiple_inserts():
    tree = IntervalTree()
    tree.insert(1, 3)
    tree.insert(4, 6)
    tree.insert(7, 9)
    result = tree.query(2, 8)
    assert len(result) == 2
    assert (4, 6) in result
    assert (7, 9) in result
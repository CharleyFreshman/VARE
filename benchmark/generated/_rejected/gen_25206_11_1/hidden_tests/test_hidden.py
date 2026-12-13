from impl import IntervalTree


def test_query_no_overlap():
    tree = IntervalTree()
    tree.insert(5, 10, 'a')
    res = tree.query(0, 3)
    assert len(res) == 0


def test_query_exact_match():
    tree = IntervalTree()
    tree.insert(3, 7, 'x')
    res = tree.query(3, 7)
    assert (3, 7, 'x') in res


def test_query_contained_in_interval():
    tree = IntervalTree()
    tree.insert(0, 20, 'outer')
    tree.insert(5, 10, 'inner')
    res = tree.query(5, 10)
    assert (0, 20, 'outer') in res
    assert (5, 10, 'inner') in res


def test_query_multiple_overlaps():
    tree = IntervalTree()
    tree.insert(1, 5, 'a')
    tree.insert(3, 7, 'b')
    tree.insert(4, 6, 'c')
    tree.insert(6, 8, 'd')
    res = tree.query(2, 8)
    assert len(res) == 4


def test_query_adjacent_intervals():
    tree = IntervalTree()
    tree.insert(0, 5, 'a')
    tree.insert(5, 10, 'b')
    res = tree.query(0, 10)
    assert (0, 5, 'a') in res
    assert (5, 10, 'b') in res
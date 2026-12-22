from impl import merge_ranges


def test_touching():
    assert merge_ranges([(1, 2), (2, 3)]) == {'merged': [(1, 3)], 'total': 3}


def test_contained():
    assert merge_ranges([(1, 10), (2, 3)]) == {'merged': [(1, 10)], 'total': 10}


def test_adjacent():
    assert merge_ranges([(1, 2), (3, 4)]) == {'merged': [(1, 2), (3, 4)], 'total': 4}


def test_empty():
    assert merge_ranges([]) == {'merged': [], 'total': 0}

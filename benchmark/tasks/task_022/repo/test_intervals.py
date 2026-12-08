from intervals import merge


def test_merge_overlap():
    assert merge([(1, 3), (2, 5)]) == [(1, 5)]


def test_unsorted_input():
    assert merge([(5, 7), (1, 2)]) == [(1, 2), (5, 7)]


def test_empty():
    assert merge([]) == []

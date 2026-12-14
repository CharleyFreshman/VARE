from impl import merge_intervals


def test_touching():
    assert merge_intervals([(1, 2), (2, 3)]) == [(1, 3)]

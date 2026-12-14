from impl import group_by_key


def test_group():
    assert group_by_key([('a', 1), ('a', 2)]) == {'a': [1, 2]}

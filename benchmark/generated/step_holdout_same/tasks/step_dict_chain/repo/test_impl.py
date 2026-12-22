from impl import dict_chain


def test_hit():
    assert dict_chain({'a': {'b': 1}}, ['a', 'b'], 0) == 1


def test_missing():
    assert dict_chain({'a': {}}, ['a', 'b'], 0) == 0


def test_not_dict():
    assert dict_chain({'a': 1}, ['a', 'b'], 0) == 0

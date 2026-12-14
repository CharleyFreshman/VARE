from impl import sort_by_len


def test_order():
    assert sort_by_len(['ccc', 'a', 'bb']) == ['a', 'bb', 'ccc']

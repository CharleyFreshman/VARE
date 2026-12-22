from impl import summarize


def test_none_value():
    assert summarize([{'v': 1}, {'v': None}]) == {'n': 2, 'sum': 1}


def test_empty():
    assert summarize([]) == {'n': 0, 'sum': 0}


def test_missing_key():
    assert summarize([{'x': 1}]) == {'n': 1, 'sum': 0}

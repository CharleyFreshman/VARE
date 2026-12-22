from impl import run_length


def test_counts():
    assert run_length('aab') == [('a', 2), ('b', 1)]


def test_empty():
    assert run_length([]) == []

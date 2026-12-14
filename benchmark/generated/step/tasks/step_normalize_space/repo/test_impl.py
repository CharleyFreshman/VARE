from impl import normalize_space


def test_space():
    assert normalize_space('  a  b ') == 'a b'

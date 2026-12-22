from impl import ellipsis_truncate


def test_no_cut():
    assert ellipsis_truncate('abcdef', 10) == 'abcdef'


def test_multibyte():
    assert ellipsis_truncate('abcd中文', 9) == 'abcd…'


def test_too_small():
    assert ellipsis_truncate('abc', 1) == ''

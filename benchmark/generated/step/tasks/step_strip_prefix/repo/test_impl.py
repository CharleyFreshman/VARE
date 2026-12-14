from impl import strip_prefix


def test_strip():
    assert strip_prefix('ab_rest', 'ab_') == 'rest'

from impl import first_index


def test_index():
    assert first_index(['a', 'b'], 'b') == 1

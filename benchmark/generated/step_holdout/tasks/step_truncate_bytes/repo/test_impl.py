from impl import truncate_bytes


def test_multibyte():
    assert truncate_bytes('中文', 4) == '中'

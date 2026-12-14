from impl import valid_email


def test_domain():
    assert valid_email('a@b.co') is True and valid_email('a@b') is False

from app import retry_count


def test_default_retries():
    assert retry_count() == 3


def test_user_override():
    assert retry_count({"retries": 5}) == 5

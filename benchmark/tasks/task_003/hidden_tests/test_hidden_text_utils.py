from text_utils import is_palindrome


def test_case_insensitive():
    assert is_palindrome("Level") is True


def test_non_palindrome():
    assert is_palindrome("abc") is False


def test_ignore_spaces_and_punctuation():
    assert is_palindrome("A man, a plan, a canal: Panama") is True


def test_empty_string():
    assert is_palindrome("") is True

from wordfreq import top_words


def test_empty_text():
    assert top_words("", 3) == []


def test_k_larger_than_vocab():
    assert top_words("x y", 5) == [("x", 1), ("y", 1)]


def test_tie_break_alphabetical():
    assert top_words("bb aa", 2) == [("aa", 1), ("bb", 1)]


def test_case_insensitive():
    assert top_words("Go go GO", 1) == [("go", 3)]

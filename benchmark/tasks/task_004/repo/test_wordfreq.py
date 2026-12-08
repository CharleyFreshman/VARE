from wordfreq import top_words


def test_top_words_basic():
    assert top_words("a b a", 2) == [("a", 2), ("b", 1)]

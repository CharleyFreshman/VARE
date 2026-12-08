from combine import preprocess_text as preprocess_combine
from gbdt_char import preprocess_text as preprocess_gbdt_char
from textprep import preprocess_text


def test_idempotent():
    text = "  Привет \u200bWORLD, 2024!! "
    once = preprocess_text(text)
    assert preprocess_text(once) == once


def test_non_string_input():
    assert preprocess_text(None) == "none"
    assert preprocess_text(123) == "123"


def test_only_removed_chars():
    assert preprocess_text("\u200b\u202e①②③") == ""
    assert preprocess_text("   ") == ""


def test_max_words_boundary_unchanged():
    text = " ".join(f"w{i}" for i in range(512))
    assert preprocess_text(text).split() == text.split()


def test_truncation_keeps_both_ends():
    text = " ".join(f"t{i}" for i in range(2000))
    tokens = preprocess_text(text).split()
    assert len(tokens) == 512
    assert tokens[:3] == ["t0", "t1", "t2"]
    assert tokens[-3:] == ["t1997", "t1998", "t1999"]


def test_digits_preserved():
    assert preprocess_text("Model v2 has 128 units.") == "model v2 has 128 units."


def test_whitespace_collapsed():
    assert preprocess_text("a\t\t b\n\nc   d") == "a b c d"


def test_empty_string():
    assert preprocess_text("") == ""


def test_entrypoints_share_implementation():
    text = "а \u200b Тест 99"
    expected = preprocess_text(text)
    assert preprocess_combine(text) == expected
    assert preprocess_gbdt_char(text) == expected

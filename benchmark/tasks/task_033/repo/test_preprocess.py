from combine import preprocess_text as preprocess_combine
from gbdt_char import preprocess_text as preprocess_gbdt_char
from textprep import preprocess_text

SAMPLES = [
    "Hello\u200bWorld",
    "аpple and оrange, 42 items!",
    "  Mixed   CASE\ttext.  ",
    "①订单 编号№ 12 请查收",
]


def test_three_entrypoints_agree():
    for sample in SAMPLES:
        expected = preprocess_text(sample)
        assert preprocess_combine(sample) == expected
        assert preprocess_gbdt_char(sample) == expected


def test_zero_width_removed():
    assert preprocess_text("abc\u200bdef\u202eghi") == "abcdefghi"


def test_homoglyph_and_digits():
    assert preprocess_text("аpple 7") == "apple 7"


def test_truncation_keeps_head_and_tail():
    words = [f"word{i}" for i in range(600)]
    words[3] = "①②③"
    tokens = preprocess_text(" ".join(words)).split()
    assert len(tokens) == 512
    assert tokens[0] == "word0"
    assert tokens[-1] == "word599"

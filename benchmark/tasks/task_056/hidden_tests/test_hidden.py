from bm25 import BM25
from judge import parse_label, rule_label
from parsing import parse_full_text, tokenize
from pipeline import verify


def test_idf_positive_for_common_terms():
    toks = [
        tokenize("sleep sleep density"),
        tokenize("sleep density"),
        tokenize("sleep volume"),
    ]
    assert BM25(toks).idf["sleep"] > 0


def test_ragged_paragraph_lists_align_by_index():
    ft = str({"section_name": ["A", "B", "C"], "paragraphs": [["alpha text"], ["beta text"]]})
    assert parse_full_text(ft) == [("A", "alpha text"), ("B", "beta text")]


def test_decimal_number_mismatch_rejected():
    passages = [("2", "Results", "Acute sleep loss increased cortical synaptic density by 12%.")]
    assert rule_label("Acute sleep loss increased cortical synaptic density by 12.5%.", passages) == 0


def test_end_to_end_lifespan_paper():
    out = verify("Dietary restriction extended median lifespan by 28% in mice.")
    assert out["doc_id"] == "3"
    assert out["label"] == 1


def test_end_to_end_number_missing():
    out = verify("Dietary restriction extended median lifespan by 31% in mice.")
    assert out["label"] == 0


def test_parse_label_from_model_text():
    assert parse_label('{"label": 0}') == 0
    assert parse_label("The answer is 1") == 1

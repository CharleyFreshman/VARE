from judge import rule_label
from parsing import load_corpus
from pipeline import CORPUS, verify

SLEEP_RESULT = (
    "Chronic sleep deprivation reduced synaptic density by 12.5% in the hippocampus after 8 weeks."
)


def test_sections_stay_aligned_with_paragraphs():
    units, _, _ = load_corpus(CORPUS)
    pairs = {(doc_id, name): text for doc_id, name, text in units}
    assert "12.5%" in pairs[("1", "Results")]
    assert "reduced hippocampal synaptic density" in pairs[("1", "Results")]


def test_query_terms_locate_expected_paper():
    out = verify(SLEEP_RESULT)
    assert out["doc_id"] == "1"
    assert out["section"] == "Results"
    assert out["label"] == 1


def test_passage_negation_rejects_statement():
    passages = [("4", "Results", "Sleep deprivation does not alter hippocampal volume in adult mice.")]
    assert rule_label("Sleep deprivation alters hippocampal volume.", passages) == 0
    assert rule_label("Sleep deprivation does not alter hippocampal volume.", passages) == 1

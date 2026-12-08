import copy

import pytest

from locator import Locator

DOCS = [
    {"review_id": "A", "title": "delta survey", "abstract": "field notes",
     "sections": [{"name": "intro", "text": "wetland carbon stock sampling"},
                  {"name": "detail", "text": "wetland hydrology"}]},
    {"review_id": "B", "title": "wetland carbon stock atlas",
     "abstract": "wetland carbon stock review",
     "sections": [{"name": "overview", "text": "regional sediment budget"}]},
    {"review_id": "C", "title": "marsh note", "abstract": "brief",
     "sections": [{"name": "results", "text": "wetland carbon stock wetland carbon stock"}]},
]


def doc(rid, sections, title="", abstract=""):
    return {"review_id": rid, "title": title, "abstract": abstract, "sections": sections}


def test_tied_sections_pick_first_and_appear_once():
    docs = [doc("X", [{"name": "s1", "text": "wetland carbon"},
                      {"name": "s2", "text": "wetland carbon"}], title="wetland note")]
    out = Locator(docs).rank("wetland carbon")
    assert len(out) == 1
    assert out[0]["section_name"] == "s1"
    assert out[0]["rank"] == 1


def test_same_review_id_different_sections_counted_once():
    docs = [doc("X", [{"name": "a", "text": "wetland carbon stock"},
                      {"name": "b", "text": "carbon stock"}], title="delta survey"),
            doc("Y", [{"name": "c", "text": "stock"}], title="budget note"),
            doc("Z", [{"name": "d", "text": "unrelated"}], title="marsh"),
            doc("W", [{"name": "e", "text": "unrelated text"}], title="archive")]
    out = Locator(docs).rank("wetland carbon stock", top_k=10)
    ids = [r["review_id"] for r in out]
    assert ids == ["X", "Y", "Z", "W"]
    assert ids.count("X") == 1


def test_no_overlap_returns_all_zero_in_corpus_order():
    docs = [doc("K1", [{"name": "n1", "text": "alpha beta"}], title="first"),
            doc("K2", [{"name": "n2", "text": "gamma delta"}, {"name": "n3", "text": "epsilon"}],
                title="second"),
            doc("K3", [{"name": "n4", "text": "zeta"}], title="third")]
    out = Locator(docs).rank("nothing matches here", top_k=5)
    assert [r["review_id"] for r in out] == ["K1", "K2", "K3"]
    assert all(r["document_score"] == 0.0 and r["section_score"] == 0.0 for r in out)
    assert [r["rank"] for r in out] == [1, 2, 3]


def test_top_k_huge_returns_all_documents():
    assert len(Locator(DOCS).rank("wetland carbon stock", top_k=999)) == 3


def test_empty_corpus_raises():
    with pytest.raises(ValueError):
        Locator([]).rank("wetland carbon stock")


@pytest.mark.parametrize("top_k", [0, -1])
def test_invalid_top_k_raises(top_k):
    with pytest.raises(ValueError):
        Locator(DOCS).rank("wetland carbon stock", top_k=top_k)


def test_repeated_calls_are_deterministic():
    lc = Locator(DOCS)
    first = lc.rank("wetland carbon stock", top_k=5)
    assert lc.rank("wetland carbon stock", top_k=5) == first
    assert lc.rank("wetland carbon stock", top_k=5) == first


def test_rank_does_not_mutate_docs():
    docs = copy.deepcopy(DOCS)
    Locator(docs).rank("wetland carbon stock", top_k=5)
    assert docs == DOCS


def test_document_score_is_non_increasing():
    out = Locator(DOCS).rank("wetland carbon stock", top_k=5)
    scores = [r["document_score"] for r in out]
    assert scores == sorted(scores, reverse=True)
    assert out[0]["review_id"] == Locator(DOCS).locate("wetland carbon stock")[0][0]

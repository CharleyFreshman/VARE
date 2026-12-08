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


def test_rank_is_document_level():
    out = Locator(DOCS).rank("wetland carbon stock", top_k=3)
    assert [r["review_id"] for r in out] == ["C", "A", "B"]
    assert [r["rank"] for r in out] == [1, 2, 3]
    assert [r["section_name"] for r in out] == ["results", "intro", "overview"]


def test_top1_matches_locate():
    lc = Locator(DOCS)
    best, _ = lc.locate("wetland carbon stock")
    assert lc.rank("wetland carbon stock", top_k=1)[0]["review_id"] == best[0]


def test_top_k_larger_than_docs_returns_each_doc_once():
    out = Locator(DOCS).rank("wetland carbon stock", top_k=10)
    assert len(out) == 3
    assert sorted(r["review_id"] for r in out) == ["A", "B", "C"]


def test_document_score_carries_title_boost():
    out = {r["review_id"]: r for r in Locator(DOCS).rank("wetland carbon stock", top_k=5)}
    assert "B" in out
    assert out["B"]["document_score"] > out["B"]["section_score"]
    assert out["B"]["section_score"] == 0.0

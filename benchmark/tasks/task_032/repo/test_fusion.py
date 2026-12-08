import pytest

from fusion import HybridRetriever, rrf_fuse

LANE_BM25 = [("A", "s1"), ("B", "s1"), ("C", "s1")]
LANE_DENSE = [("C", "s1"), ("B", "s1"), ("D", "s1")]


def test_fusion_scores_and_ranks():
    out = rrf_fuse([LANE_BM25, LANE_DENSE], k=60, top_k=5)
    assert [r["review_id"] for r in out] == ["C", "B", "A", "D"]
    assert [r["section_name"] for r in out] == ["s1"] * 4
    assert [r["rank"] for r in out] == [1, 2, 3, 4]
    got = {r["review_id"]: r["score"] for r in out}
    assert got["C"] == pytest.approx(1 / 63 + 1 / 61)
    assert got["B"] == pytest.approx(1 / 62 + 1 / 62)
    assert got["A"] == pytest.approx(1 / 61)
    assert got["D"] == pytest.approx(1 / 63)


def test_bm25_mode_keeps_bm25_order():
    retriever = HybridRetriever(lambda s: list(LANE_BM25),
                                lambda s: [("D", "s1"), ("A", "s1")],
                                mode="bm25")
    out = retriever.search("carbon stock")
    assert [r["review_id"] for r in out] == ["A", "B", "C"]
    assert [r["rank"] for r in out] == [1, 2, 3]


def test_weights_scale_lanes():
    out = rrf_fuse([LANE_BM25, LANE_DENSE], weights=(1.0, 0.0), k=60, top_k=5)
    got = {r["review_id"]: r["score"] for r in out}
    assert [r["review_id"] for r in out] == ["A", "B", "C", "D"]
    assert got["A"] == pytest.approx(1 / 61)
    assert got["B"] == pytest.approx(1 / 62)
    assert got["C"] == pytest.approx(1 / 63)
    assert got["D"] == pytest.approx(0.0)


def test_top_k_truncates_after_fusion():
    out = rrf_fuse([LANE_BM25, LANE_DENSE], top_k=2)
    assert [r["review_id"] for r in out] == ["C", "B"]
    assert [r["rank"] for r in out] == [1, 2]

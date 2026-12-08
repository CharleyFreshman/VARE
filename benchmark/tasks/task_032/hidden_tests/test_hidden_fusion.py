import pytest

from fusion import HybridRetriever, rrf_fuse


def test_empty_lanes_return_empty_list():
    assert rrf_fuse([]) == []
    assert rrf_fuse([[], []]) == []


def test_duplicate_key_in_same_lane_counted_once():
    out = rrf_fuse([[("A", "s1"), ("A", "s1")], [("A", "s1")]])
    assert len(out) == 1
    assert out[0]["score"] == pytest.approx(1 / 61 + 1 / 61)


def test_same_section_name_different_review_not_merged():
    out = rrf_fuse([[("R1", "abstract")], [("R2", "abstract")]], k=60)
    assert len(out) == 2
    assert sorted(r["review_id"] for r in out) == ["R1", "R2"]
    assert all(r["score"] == pytest.approx(1 / 61) for r in out)
    assert [r["review_id"] for r in out] == ["R1", "R2"]


def test_zero_weight_lane_is_ignored():
    out = rrf_fuse([[], [("Z", "s1")]], weights=(0.5, 1.0))
    assert [(r["review_id"], r["score"]) for r in out] == [("Z", pytest.approx(1 / 61))]
    out = rrf_fuse([[("A", "s1")], [("B", "s1")]], weights=(0.0, 1.0))
    assert [r["review_id"] for r in out] == ["B", "A"]
    assert {r["review_id"]: r["score"] for r in out}["A"] == 0.0


def test_top_k_beyond_result_count_returns_all():
    lanes = [[("A", "x"), ("B", "x")], [("C", "x")]]
    out = rrf_fuse(lanes, top_k=50)
    assert len(out) == 3
    assert [r["rank"] for r in out] == [1, 2, 3]


def test_ties_keep_first_appearance_order():
    out = rrf_fuse([[("B", "s2")], [("A", "s1")]])
    assert [r["review_id"] for r in out] == ["B", "A"]
    out = rrf_fuse([[("A", "s1")], [("B", "s2")]])
    assert [r["review_id"] for r in out] == ["A", "B"]


@pytest.mark.parametrize("bad", [(-1.0, 1.0), (1.0, -0.5)])
def test_negative_weight_rejected(bad):
    with pytest.raises(ValueError):
        rrf_fuse([[("A", "s1")], [("B", "s1")]], weights=bad)


def test_weight_length_mismatch_rejected():
    with pytest.raises(ValueError):
        rrf_fuse([[("A", "s1")], [("B", "s1")]], weights=(1.0,))
    with pytest.raises(ValueError):
        rrf_fuse([[("A", "s1")]], weights=(1.0, 1.0, 1.0))


def test_invalid_k_and_top_k_rejected():
    with pytest.raises(ValueError):
        rrf_fuse([[("A", "s1")]], k=-1)
    with pytest.raises(ValueError):
        rrf_fuse([[("A", "s1")]], top_k=0)


def test_dense_failure_falls_back_to_bm25():
    def dense(statement):
        raise RuntimeError("dense service down")

    retriever = HybridRetriever(lambda s: [("A", "s1"), ("B", "s1")], dense, top_k=5)
    out = retriever.search("query")
    assert [r["review_id"] for r in out] == ["A", "B"]
    assert out[0]["score"] == pytest.approx(1 / 61)


def test_bm25_mode_never_calls_dense():
    calls = []

    def dense(statement):
        calls.append(statement)
        raise RuntimeError("must not be called")

    retriever = HybridRetriever(lambda s: [("A", "s1")], dense, mode="bm25")
    assert [r["review_id"] for r in retriever.search("q")] == ["A"]
    assert calls == []

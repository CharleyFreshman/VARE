"""P1-03 检索测试：BM25 命中、task_family 元数据加成、归档过滤与预算截断。"""

from vare.memory.controller import MEMORY_HEADER, MemoryController
from vare.memory.retrieval import BM25, rank, tokenize
from vare.memory.schemas import EvidenceStatus, MemoryRecord
from vare.memory.store import MemoryStore


def rec(mid, content, family="", status="candidate"):
    return MemoryRecord(
        memory_id=mid,
        memory_type="episodic",
        source_run_id="run-1",
        task_family=family,
        content=content,
        summary=content,
        evidence_refs=["run-1:trajectory.jsonl"],
        status=status,
        evidence_status=status,
    )


def test_tokenize_handles_code_and_chinese():
    toks = tokenize("Return None 而不是 'NONE' in parse_rows")
    assert "return" in toks and "none" in toks and "parse_rows" in toks
    assert "而" in toks


def test_bm25_prefers_matching_document():
    index = BM25(["peer cohort minimum size fallback", "tenant isolation datastore"])
    scores = index.scores("peer minimum size")
    assert scores[0] > scores[1] == 0


def test_rank_filters_archived_and_boosts_family():
    records = [
        rec("a", "cache invalidation on datasource reload", family="cache"),
        rec("b", "cache invalidation on datasource reload", family="other"),
        rec("c", "cache invalidation archived", family="cache", status="archived"),
    ]
    ranked = rank(records, "cache invalidation", task_family="cache")
    ids = [r.memory_id for r, _ in ranked]
    assert "c" not in ids
    assert ids[0] == "a"
    assert len(ranked) == 2


def test_controller_no_memory_returns_empty(tmp_path):
    with MemoryStore(tmp_path / "m.db") as store:
        store.put(rec("a", "peer minimum cohort"))
        ctrl = MemoryController(store, enabled=False)
        usage = ctrl.retrieve("peer cohort")
        assert not usage.enabled and usage.block == "" and usage.memory_ids == []
        assert ctrl.observe(tmp_path / "no-log") is None


def test_controller_injects_and_respects_budget(tmp_path):
    with MemoryStore(tmp_path / "m.db") as store:
        for i in range(4):
            store.put(rec(f"m{i}", f"peer cohort minimum size rule {i} " * 4, family="peer"))
        ctrl = MemoryController(store, top_k=2, max_tokens=120)
        usage = ctrl.retrieve("peer cohort minimum size", task_family="peer")
        assert usage.block.startswith(MEMORY_HEADER)
        assert 1 <= len(usage.memory_ids) <= 2
        assert usage.injected_tokens <= 120
        assert usage.injected_chars == len(usage.block)


def test_controller_skips_item_that_exceeds_budget(tmp_path):
    with MemoryStore(tmp_path / "m.db") as store:
        store.put(rec("big", "peer " * 500))
        ctrl = MemoryController(store, top_k=3, max_tokens=10)
        usage = ctrl.retrieve("peer")
        assert usage.memory_ids == [] and usage.block == ""
        assert usage.skipped_over_budget == 1

"""P1 适用性判断与任务规格冲突测试。"""

from datetime import datetime, timezone

from vare.memory.applicability import detect_conflicts, explain_applicability, is_applicable
from vare.memory.consolidation import resolve_conflict
from vare.memory.retrieval import rank
from vare.memory.schemas import EvidenceStatus, MemoryRecord
from vare.memory.store import MemoryStore


def rec(mid, action, *, family="contract", status="verified", scope=None, confidence=0.8):
    return MemoryRecord(
        memory_id=mid,
        memory_type="semantic",
        source_run_id="run-1",
        task_id="t-1",
        task_family=family,
        content=action,
        summary=action,
        recommended_action=action,
        applicability_scope=scope or {},
        evidence_refs=["run-1:hidden_ok=True"],
        status=status,
        evidence_status=status,
        confidence=confidence,
    )


def test_scope_terms_spec_version_and_verified_gate():
    r = rec(
        "a",
        "check whitespace",
        scope={"spec_version": "v2", "required_terms": ["导出"], "forbidden_terms": ["deprecated"]},
    )
    assert is_applicable(r, "账单导出 CSV", task_family="contract", spec_version="v2")
    assert not is_applicable(r, "账单导出 CSV", spec_version="v1")
    assert not is_applicable(r, "账单导出 CSV 旧 deprecated 模式")
    assert not is_applicable(r, "与题面无关", spec_version="v2")
    candidate = rec("b", "check whitespace", status="candidate")
    assert not is_applicable(candidate, "x", verified_only=True)
    assert not is_applicable(r, "x", min_confidence=0.9)


def test_scope_expiry_boundary():
    r = rec("a", "rule", scope={"expires_at": 100.0})
    assert is_applicable(r, "rule", now=99.9)
    assert not is_applicable(r, "rule", now=100.0)
    info = explain_applicability(r, "rule", now=100.0)
    assert not info["applicable"] and "scope-expired" in info["reasons"]


def test_detect_conflicts_and_resolve_deprecates_loser(tmp_path):
    left = rec("a", "use strip fallback", scope={"conflict_key": "spec-1"})
    right = rec("b", "drop blank rows", scope={"conflict_key": "spec-1"})
    assert detect_conflicts([left, right])
    with MemoryStore(tmp_path / "m.db") as store:
        store.put(left)
        store.put(right)
        winner, loser = resolve_conflict(store, "a", "b", reason="spec-conflict")
        assert winner.conflict_count == 1 and loser.status is EvidenceStatus.DEPRECATED
        assert loser.conflict_count == 1
        assert store.get("b").status is EvidenceStatus.DEPRECATED


def test_rank_verified_only_and_spec_filters():
    good = rec("good", "csv escape")
    old_spec = rec("old", "csv escape", scope={"spec_version": "v1"})
    candidate = rec("cand", "csv escape", status="candidate")
    ranked = rank(
        [good, old_spec, candidate],
        "csv escape",
        task_family="contract",
        verified_only=True,
        spec_version="v2",
    )
    assert [r.memory_id for r, _ in ranked] == ["good"]

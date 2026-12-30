"""证据巩固、过时降权、错误记忆纠正与 Evidence-Guided 检索测试。"""

from datetime import datetime, timezone

from vare.memory.consolidation import consolidate, mark_stale, record_feedback
from vare.memory.controller import MemoryController
from vare.memory.retrieval import applicable
from vare.memory.schemas import EvidenceStatus, MemoryRecord
from vare.memory.store import MemoryStore


def episode(mid, task_id, family, *, success=True, action="修改 src/parse.py", updated="2026-12-25T00:00:00+00:00"):
    refs = [f"{mid}:trajectory.jsonl", f"{mid}:public_ok=True", f"{mid}:hidden_ok={success}"]
    return MemoryRecord(
        memory_id=mid,
        memory_type="episodic",
        task_id=task_id,
        task_family=family,
        source_run_id=mid,
        content=f"任务 {task_id} 结果 {'success' if success else 'failure'}",
        summary=f"{task_id} 经验",
        applicability_scope={"changed_files": ["src/parse.py"]},
        recommended_action=action,
        observed_outcome="success" if success else "failure",
        evidence_refs=refs,
        success_count=1 if success else 0,
        failure_count=0 if success else 1,
        updated_at=updated,
    )


def test_consolidate_promotes_only_verified_success_and_merges_family(tmp_path):
    with MemoryStore(tmp_path / "m.db") as store:
        store.put(episode("ep-1", "mem_a", "contract", action="导出前先转义所有文本字段"))
        store.put(episode("ep-2", "mem_b", "contract", action="金额字符串先移除千分位逗号"))
        store.put(episode("ep-bad", "mem_c", "contract", success=False, action="错误经验"))
        result = consolidate(store)
        assert result["promoted"] == ["sem-contract"]
        sem = store.get("sem-contract")
        assert sem is not None
        assert sem.memory_type == "semantic"
        assert sem.status is EvidenceStatus.VERIFIED
        assert sem.success_count == 2
        assert len(sem.supporting_episode_ids) == 2
        assert "src/parse.py" in sem.applicability_scope["changed_files"]
        assert store.get("ep-bad").status is EvidenceStatus.CANDIDATE
        assert "ep-bad" not in sem.supporting_episode_ids
        # 二次巩固不重复计数
        again = consolidate(store)
        assert again["promoted"] == [] and again["merged"] == 0
        assert store.get("sem-contract").success_count == 2


def test_evidence_guided_controller_excludes_candidate_and_failed(tmp_path):
    with MemoryStore(tmp_path / "m.db") as store:
        store.put(episode("ep-1", "mem_a", "contract", action="导出前先转义所有文本字段"))
        store.put(episode("ep-bad", "mem_c", "contract", success=False, action="错误经验"))
        consolidate(store)
        raw = MemoryController(store)
        guided = MemoryController(store, evidence_guided=True)
        raw_ids = set(raw.retrieve("导出 CSV 转义", task_family="contract").memory_ids)
        guided_usage = guided.retrieve("导出 CSV 转义", task_family="contract")
        assert "ep-bad" in raw_ids and "sem-contract" in raw_ids
        assert guided_usage.memory_ids == ["sem-contract"]


def test_feedback_disputes_and_recovers(tmp_path):
    with MemoryStore(tmp_path / "m.db") as store:
        store.put(episode("ep-1", "mem_a", "contract"))
        consolidate(store)
        failed = record_feedback(store, "sem-contract", False, reason="hidden failed")
        assert failed.status is EvidenceStatus.DISPUTED and failed.failure_count == 1
        ctrl = MemoryController(store, evidence_guided=True)
        assert ctrl.retrieve("修改 parse", task_family="contract").memory_ids == []
        recovered = record_feedback(store, "sem-contract", True, reason="reuse ok")
        assert recovered.status is EvidenceStatus.VERIFIED and recovered.success_count == 2
        assert ctrl.retrieve("修改 parse", task_family="contract").memory_ids == ["sem-contract"]
        record_feedback(store, "sem-contract", False)
        deprecated = record_feedback(store, "sem-contract", False)
        assert deprecated.status is EvidenceStatus.DEPRECATED


def test_stale_verified_memory_is_deprecated_and_filtered(tmp_path):
    now = datetime(2026, 12, 25, 2, 0, tzinfo=timezone.utc).timestamp()
    with MemoryStore(tmp_path / "m.db") as store:
        # 手工写入两条 verified，分别新旧
        for mid, stamp in (("sem-old", "2026-12-25T00:00:00+00:00"), ("sem-new", "2026-12-25T01:50:00+00:00")):
            store.put(
                MemoryRecord(
                    memory_id=mid,
                    memory_type="semantic",
                    source_run_id="run-1",
                    task_family="contract",
                    content="规则",
                    summary="规则",
                    evidence_refs=["run-1:hidden_ok=True"],
                    status=EvidenceStatus.VERIFIED,
                    evidence_status=EvidenceStatus.VERIFIED,
                    updated_at=stamp,
                )
            )
        stale = mark_stale(store, max_age_s=3600, now=now)
        assert stale == ["sem-old"]
        assert store.get("sem-old").status is EvidenceStatus.DEPRECATED
        ctrl = MemoryController(store, evidence_guided=True, max_age_s=3600, clock=lambda: now)
        assert ctrl.retrieve("规则", task_family="contract").memory_ids == ["sem-new"]


def test_controller_on_outcome_only_updates_in_evidence_guided(tmp_path):
    with MemoryStore(tmp_path / "m.db") as store:
        store.put(episode("ep-1", "mem_a", "contract"))
        consolidate(store)
        raw = MemoryController(store)
        raw.retrieve("经验", task_family="contract")
        raw.on_outcome(["sem-contract"], False)
        assert store.get("sem-contract").status is EvidenceStatus.VERIFIED
        guided = MemoryController(store, evidence_guided=True)
        usage = guided.retrieve("经验", task_family="contract")
        guided.on_outcome(usage.memory_ids, False, reason="hidden failed")
        assert store.get("sem-contract").status is EvidenceStatus.DISPUTED


def test_applicable_verified_only_requires_evidence_refs():
    record = MemoryRecord(
        memory_id="v",
        memory_type="semantic",
        source_run_id="run-1",
        content="x",
        summary="x",
        status=EvidenceStatus.VERIFIED,
        evidence_status=EvidenceStatus.VERIFIED,
        evidence_refs=["run-1:hidden_ok=True"],
    )
    assert applicable(record, verified_only=True)

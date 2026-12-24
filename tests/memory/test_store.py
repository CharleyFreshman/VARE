"""P1-01 存储测试：SQLite 往返、过滤、状态流转、快照恢复、JSON 证据。"""

import pytest

from vare.memory.schemas import EvidenceStatus, MemoryRecord
from vare.memory.store import EvidenceStore, MemoryStore


def make(mid="m-1", **over):
    base = dict(
        memory_id=mid,
        memory_type="episodic",
        source_run_id="run-1",
        task_id="real_02",
        task_family="api-contract",
        content="peer 不足时返回 None 而非 NONE",
        summary="insufficient peers must return None",
        evidence_refs=["run-1:hidden_ok=False"],
    )
    base.update(over)
    return MemoryRecord(**base)


def test_put_get_list_and_reopen(tmp_path):
    db = tmp_path / "memory.db"
    with MemoryStore(db) as store:
        store.put(make("m-1"))
        store.put(make("m-2", task_family="state-machine", memory_type="semantic"))
        assert store.get("m-1").content.startswith("peer")
        assert len(store.list()) == 2
        assert [r.memory_id for r in store.list(task_family="state-machine")] == ["m-2"]
        assert [r.memory_id for r in store.list(memory_type="episodic")] == ["m-1"]
    with MemoryStore(db) as store:
        assert store.get("m-2").task_family == "state-machine"


def test_put_is_upsert_and_persists_version(tmp_path):
    with MemoryStore(tmp_path / "m.db") as store:
        store.put(make())
        store.put(make(content="更新后的内容"))
        assert store.get("m-1").content == "更新后的内容"
        assert len(store.list()) == 1


def test_transition_requires_existing_and_records_history(tmp_path):
    with MemoryStore(tmp_path / "m.db") as store:
        store.put(make())
        updated = store.transition("m-1", EvidenceStatus.VERIFIED, reason="重放验证通过")
        assert updated.status is EvidenceStatus.VERIFIED
        assert updated.version == 2
        assert store.get("m-1").history[-1]["to"] == "verified"
        with pytest.raises(KeyError):
            store.transition("nope", EvidenceStatus.VERIFIED, reason="x")


def test_snapshot_and_restore(tmp_path):
    with MemoryStore(tmp_path / "m.db") as store:
        store.put(make())
        snap = store.snapshot(tmp_path / "snap")
    assert snap.name == "memory.db"
    restored = MemoryStore.restore(tmp_path / "snap", tmp_path / "restored.db")
    try:
        assert restored.get("m-1").memory_id == "m-1"
    finally:
        restored.close()
    with pytest.raises(FileNotFoundError):
        MemoryStore.restore(tmp_path / "missing", tmp_path / "x.db")


def test_evidence_store_roundtrip(tmp_path):
    ev = EvidenceStore(tmp_path / "evidence")
    ev.save("ep-run/1:test", {"ok": True, "note": "证据"})
    assert ev.list_ids() == ["ep-run_1_test"]
    assert ev.load("ep-run/1:test")["ok"] is True
    with pytest.raises(FileNotFoundError):
        ev.load("missing")

"""P1-02 / P1-08 Episodic 抽取与 Verifier 结果绑定测试。"""

import json

import pytest

from vare.memory.controller import MemoryController
from vare.memory.episodic import extract_episode
from vare.memory.schemas import EvidenceStatus
from vare.memory.store import EvidenceStore, MemoryStore


def write_run(log_dir, *, success=True):
    log_dir.mkdir(parents=True, exist_ok=True)
    events = [
        {
            "type": "run_start",
            "run_id": log_dir.name,
            "task_id": "task_001",
            "goal": "修复 add 的错误实现",
            "model": "mock",
        },
        {"type": "tool", "step": 1, "name": "read_file", "arguments": {"path": "calc.py"}, "ok": True},
        {"type": "tool", "step": 2, "name": "edit_file", "arguments": {"path": "calc.py"}, "ok": True},
        {"type": "run_end", "run_id": log_dir.name, "task_id": "task_001", "steps": 3, "final_content": "已修复", "usage": {"total_tokens": 1234}},
    ]
    (log_dir / "trajectory.jsonl").write_text(
        "\n".join(json.dumps(e, ensure_ascii=False) for e in events) + "\n", encoding="utf-8"
    )
    result = {
        "run_id": log_dir.name,
        "task_id": "task_001",
        "steps": 3,
        "final_content": "已修复",
        "usage": {"total_tokens": 1234},
        "stop_reason": "completed",
    }
    (log_dir / "result.json").write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")


def test_extract_episode_from_trajectory(tmp_path):
    log_dir = tmp_path / "task_001-run"
    write_run(log_dir)
    episode = extract_episode(
        log_dir, outcome={"success": True, "public_ok": True, "hidden_ok": True}, task_family="contract"
    )
    assert episode.memory_type == "episodic"
    assert episode.source_run_id == "task_001-run"
    assert episode.task_family == "contract"
    assert episode.status is EvidenceStatus.CANDIDATE
    assert episode.token_cost == 1234
    assert "public_ok=True" in " ".join(episode.evidence_refs)
    assert "hidden_ok=True" in " ".join(episode.evidence_refs)
    assert episode.success_count == 1 and episode.failure_count == 0
    assert episode.observed_outcome == "success"


def test_extract_episode_failure_outcome(tmp_path):
    log_dir = tmp_path / "task_001-fail"
    write_run(log_dir)
    episode = extract_episode(log_dir, outcome={"success": False, "public_ok": True, "hidden_ok": False})
    assert episode.failure_count == 1 and episode.success_count == 0
    assert episode.observed_outcome == "failure"


def test_extract_episode_missing_trajectory(tmp_path):
    with pytest.raises(FileNotFoundError):
        extract_episode(tmp_path / "nope")


def test_controller_observe_persists_record_and_evidence(tmp_path):
    log_dir = tmp_path / "run-x"
    write_run(log_dir)
    with MemoryStore(tmp_path / "memory.db") as store:
        evidence = EvidenceStore(tmp_path / "evidence")
        ctrl = MemoryController(store, evidence=evidence)
        record = ctrl.observe(
            log_dir, outcome={"success": True, "public_ok": True, "hidden_ok": True}, task_family="contract"
        )
        assert record is not None and store.get(record.memory_id) is not None
        assert evidence.load(record.memory_id)["source_run_id"] == "run-x"

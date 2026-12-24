"""P0-05 记忆 schema 单测：字段约束、证据不变量、状态机与序列化。"""

import pytest
from pydantic import ValidationError

from vare.memory import EvidenceStatus, MemoryRecord, transition


def make(**over) -> MemoryRecord:
    base = dict(
        memory_id="m-001",
        memory_type="episodic",
        source_run_id="run-42",
        content="失败：隐藏测试要求 return None 而不是 'NONE'",
        task_id="real_02",
        task_family="api-contract",
        evidence_refs=["run-42:test_hidden.py::test_insufficient_peers"],
    )
    base.update(over)
    return MemoryRecord(**base)


def test_defaults_are_candidate_and_private():
    m = make()
    assert m.status is EvidenceStatus.CANDIDATE
    assert m.evidence_status is EvidenceStatus.CANDIDATE
    assert m.visibility == "private"
    assert m.version == 1
    assert m.history == []


def test_blank_identifiers_rejected():
    with pytest.raises(ValidationError):
        make(memory_id="   ")
    with pytest.raises(ValidationError):
        make(source_run_id="")


def test_confidence_and_counters_bounded():
    with pytest.raises(ValidationError):
        make(confidence=1.5)
    with pytest.raises(ValidationError):
        make(failure_count=-1)


def test_verified_requires_evidence():
    with pytest.raises(ValidationError):
        make(evidence_status="verified", status="verified", evidence_refs=[])
    assert make(evidence_status="verified", status="verified").evidence_refs


def test_status_must_match_evidence_status():
    with pytest.raises(ValidationError):
        make(status="verified")


def test_shared_memory_requires_roles():
    with pytest.raises(ValidationError):
        make(visibility="shared")
    assert make(visibility="shared", allowed_roles=["executor"]).allowed_roles == ["executor"]


def test_memory_type_and_visibility_are_independent():
    m = make(memory_type="procedural", visibility="shared", allowed_roles=["critic"])
    assert m.memory_type == "procedural"
    assert m.visibility == "shared"


def test_transition_records_audit_and_bumps_version():
    m = make()
    v = transition(m, EvidenceStatus.VERIFIED, reason="重放验证改善", at="2026-12-23T12:00:00+00:00")
    assert v.status is EvidenceStatus.VERIFIED
    assert v.version == 2
    assert v.updated_at == "2026-12-23T12:00:00+00:00"
    assert v.history[-1]["from"] == "candidate"
    assert v.history[-1]["reason"] == "重放验证改善"
    # 原记录不可变
    assert m.status is EvidenceStatus.CANDIDATE


def test_illegal_transitions_rejected():
    m = make()
    with pytest.raises(ValueError):
        transition(m, EvidenceStatus.DISPUTED, reason="无证据就反驳")
    archived = transition(m, EvidenceStatus.ARCHIVED, reason="过期")
    with pytest.raises(ValueError):
        transition(archived, EvidenceStatus.VERIFIED, reason="终态不可复活")


def test_json_roundtrip():
    m = transition(make(), EvidenceStatus.VERIFIED, reason="ok")
    again = MemoryRecord.from_json(m.to_json())
    assert again == m

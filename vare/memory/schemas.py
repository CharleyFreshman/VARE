"""记忆记录的统一 schema（P0-05）。

设计约束（来自 plan.txt 三、统一记忆数据模型）：
1. 四层记忆（working/episodic/semantic/procedural）与可见性（visibility）互相独立；
2. `status` 走 candidate → verified → disputed / deprecated → archived，流转要留审计；
3. 每条记忆必须可回溯到 `source_run_id` 与 `evidence_refs`，没有证据的不能标 verified。
"""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator, model_validator

MemoryType = Literal["working", "episodic", "semantic", "procedural"]
Visibility = Literal["private", "shared"]


class EvidenceStatus(str, Enum):
    """证据状态，同时充当记忆生命周期状态。"""

    CANDIDATE = "candidate"
    VERIFIED = "verified"
    DISPUTED = "disputed"
    DEPRECATED = "deprecated"
    ARCHIVED = "archived"


# 允许的状态流转：只能向前，disputed/deprecated 可被新证据拉回，archived 是终态
ALLOWED_TRANSITIONS: dict[EvidenceStatus, frozenset[EvidenceStatus]] = {
    EvidenceStatus.CANDIDATE: frozenset({EvidenceStatus.VERIFIED, EvidenceStatus.ARCHIVED}),
    EvidenceStatus.VERIFIED: frozenset({EvidenceStatus.DISPUTED, EvidenceStatus.DEPRECATED, EvidenceStatus.ARCHIVED}),
    EvidenceStatus.DISPUTED: frozenset({EvidenceStatus.VERIFIED, EvidenceStatus.DEPRECATED, EvidenceStatus.ARCHIVED}),
    EvidenceStatus.DEPRECATED: frozenset({EvidenceStatus.VERIFIED, EvidenceStatus.ARCHIVED}),
    EvidenceStatus.ARCHIVED: frozenset(),
}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class MemoryRecord(BaseModel):
    """一条长期记忆。字段与 plan.txt 三、保持一致。"""

    memory_id: str = Field(min_length=1)
    memory_type: MemoryType
    owner_agent: str = "planner"
    visibility: Visibility = "private"
    allowed_roles: list[str] = Field(default_factory=list)

    task_id: str = ""
    task_family: str = ""
    source_run_id: str = Field(min_length=1)

    content: str = Field(min_length=1)
    summary: str = ""
    preconditions: list[str] = Field(default_factory=list)
    applicability_scope: dict[str, Any] = Field(default_factory=dict)
    recommended_action: str = ""
    observed_outcome: str = ""
    evidence_refs: list[str] = Field(default_factory=list)
    supporting_episode_ids: list[str] = Field(default_factory=list)
    counterexamples: list[str] = Field(default_factory=list)

    evidence_status: EvidenceStatus = EvidenceStatus.CANDIDATE
    confidence: float = Field(default=0.5, ge=0.0, le=1.0)
    estimated_utility: float = 0.0
    success_count: int = Field(default=0, ge=0)
    failure_count: int = Field(default=0, ge=0)
    conflict_count: int = Field(default=0, ge=0)
    token_cost: int = Field(default=0, ge=0)

    created_at: str = Field(default_factory=_now)
    updated_at: str = Field(default_factory=_now)
    version: int = Field(default=1, ge=1)
    status: EvidenceStatus = EvidenceStatus.CANDIDATE
    history: list[dict[str, Any]] = Field(default_factory=list)

    @field_validator("memory_id", "source_run_id")
    @classmethod
    def _no_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("标识字段不能为空白")
        return v.strip()

    @model_validator(mode="after")
    def _status_consistency(self) -> MemoryRecord:
        if self.status is not self.evidence_status:
            raise ValueError(
                f"status 与 evidence_status 必须一致：{self.status.value} vs {self.evidence_status.value}"
            )
        # 没有证据不能算 verified：这是「可验证记忆」的核心不变量
        if self.status is EvidenceStatus.VERIFIED and not self.evidence_refs:
            raise ValueError("verified 记忆必须带 evidence_refs")
        if self.visibility == "shared" and not self.allowed_roles:
            raise ValueError("shared 记忆必须声明 allowed_roles")
        return self

    def to_json(self) -> str:
        return self.model_dump_json()

    @classmethod
    def from_json(cls, payload: str) -> MemoryRecord:
        return cls.model_validate_json(payload)


def transition(
    record: MemoryRecord,
    to: EvidenceStatus,
    *,
    reason: str,
    at: str | None = None,
) -> MemoryRecord:
    """按状态机流转，返回新记录（version+1，history 追加一条审计）。"""

    if to not in ALLOWED_TRANSITIONS[record.status]:
        raise ValueError(f"不允许的状态流转：{record.status.value} → {to.value}")
    if to is EvidenceStatus.VERIFIED and not record.evidence_refs:
        raise ValueError("verified 记忆必须带 evidence_refs")

    stamp = at or _now()
    entry = {
        "from": record.status.value,
        "to": to.value,
        "reason": reason,
        "at": stamp,
        "version": record.version + 1,
    }
    return record.model_copy(
        update={
            "status": to,
            "evidence_status": to,
            "updated_at": stamp,
            "version": record.version + 1,
            "history": [*record.history, entry],
        }
    )

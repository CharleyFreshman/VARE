"""适用性判断与冲突检测（P1/P4 基础层）。"""

from __future__ import annotations

from vare.memory.retrieval import applicable
from vare.memory.schemas import EvidenceStatus, MemoryRecord


def is_applicable(
    record: MemoryRecord,
    query: str,
    *,
    task_family: str = "",
    agent_role: str = "",
    now: float | None = None,
    max_age_s: float | None = None,
    spec_version: str | None = None,
    verified_only: bool = False,
    min_confidence: float = 0.0,
) -> bool:
    return applicable(
        record,
        task_family=task_family,
        agent_role=agent_role,
        now=now,
        max_age_s=max_age_s,
        query=query,
        spec_version=spec_version,
        verified_only=verified_only,
        min_confidence=min_confidence,
    )


def explain_applicability(
    record: MemoryRecord,
    query: str,
    *,
    task_family: str = "",
    agent_role: str = "",
    now: float | None = None,
    max_age_s: float | None = None,
    spec_version: str | None = None,
    verified_only: bool = False,
    min_confidence: float = 0.0,
) -> dict[str, object]:
    """给出通过/拒绝原因，供诊断与报告使用。"""
    reasons: list[str] = []
    if record.status is EvidenceStatus.ARCHIVED:
        reasons.append("archived")
    if verified_only and record.status is not EvidenceStatus.VERIFIED:
        reasons.append(f"not-verified:{record.status.value}")
    if verified_only and not record.evidence_refs:
        reasons.append("missing-evidence")
    if record.confidence < min_confidence:
        reasons.append("low-confidence")
    if task_family and record.task_family != task_family:
        reasons.append("family-mismatch")
    if agent_role:
        shared = record.visibility == "shared" and agent_role in record.allowed_roles
        if record.owner_agent != agent_role and not shared:
            reasons.append("role-denied")
    if now is not None and max_age_s is not None:
        stamp = record.updated_at
        from vare.memory.retrieval import _updated_ts

        ts = _updated_ts(record)
        if ts is None or now - ts > max_age_s:
            reasons.append(f"stale:{stamp}")
    scope = record.applicability_scope or {}
    if now is not None:
        expires = scope.get("expires_at")
        if isinstance(expires, (int, float)) and now >= expires:
            reasons.append("scope-expired")
    if spec_version is not None:
        rec_spec = scope.get("spec_version")
        if rec_spec is not None and str(rec_spec) != str(spec_version):
            reasons.append("spec-version-mismatch")
    if query:
        low = query.lower()
        for term in scope.get("required_terms") or []:
            if str(term).lower() not in low:
                reasons.append(f"missing-term:{term}")
        for term in scope.get("forbidden_terms") or []:
            if str(term).lower() in low:
                reasons.append(f"forbidden-term:{term}")
    return {
        "applicable": not reasons,
        "reasons": reasons,
        "status": record.status.value,
        "confidence": record.confidence,
    }


def detect_conflicts(records: list[MemoryRecord]) -> list[tuple[MemoryRecord, MemoryRecord]]:
    """同族、同作用域且建议动作相反的非归档记录视为冲突。"""
    active = [
        r
        for r in records
        if r.status is not EvidenceStatus.ARCHIVED and (r.recommended_action or "").strip()
    ]
    pairs: list[tuple[MemoryRecord, MemoryRecord]] = []
    for i, left in enumerate(active):
        for right in active[i + 1 :]:
            if left.task_family != right.task_family:
                continue
            if (left.recommended_action or "").strip() == (right.recommended_action or "").strip():
                continue
            left_key = (left.applicability_scope or {}).get("conflict_key") or left.task_id
            right_key = (right.applicability_scope or {}).get("conflict_key") or right.task_id
            if left_key and left_key == right_key:
                pairs.append((left, right))
    return pairs

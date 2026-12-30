"""证据巩固、失效降权与冲突处理（P1/P3 基线实现）。"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from vare.memory.retrieval import _updated_ts
from vare.memory.schemas import EvidenceStatus, MemoryRecord, transition
from vare.memory.store import MemoryStore


def _iso(now: float | None = None) -> str:
    if now is None:
        return datetime.now(timezone.utc).isoformat(timespec="seconds")
    return datetime.fromtimestamp(now, tz=timezone.utc).isoformat(timespec="seconds")


def _has_success_evidence(record: MemoryRecord) -> bool:
    if record.observed_outcome != "success":
        return False
    refs = " ".join(record.evidence_refs).lower()
    return "hidden_ok=true" in refs and "public_ok=true" in refs


def _lesson(record: MemoryRecord) -> str:
    action = (record.recommended_action or "").strip()
    if action:
        return f"{record.task_id or record.memory_id}: {action}"
    return f"{record.task_id or record.memory_id}: {record.summary or record.content}"


def consolidate(
    store: MemoryStore,
    *,
    now: float | None = None,
    max_age_s: float | None = None,
) -> dict[str, Any]:
    """把同族成功且带完整 Verifier 证据的 Episodic 候选归纳为 verified 的 Semantic 记忆。"""
    if max_age_s is not None:
        mark_stale(store, max_age_s=max_age_s, now=now)
    episodes = [
        r
        for r in store.all()
        if r.memory_type == "episodic" and _has_success_evidence(r)
    ]
    groups: dict[str, list[MemoryRecord]] = {}
    for record in episodes:
        key = record.task_family or record.task_id or "general"
        groups.setdefault(key, []).append(record)

    promoted: list[str] = []
    merged = 0
    stamp = _iso(now)
    for family, items in sorted(groups.items()):
        items.sort(key=lambda r: r.memory_id)
        memory_id = f"sem-{family}"
        existing = store.get(memory_id)
        lessons = [_lesson(r) for r in items]
        summary = f"已验证经验（{family}，{len(items)} 次成功）：" + "；".join(lessons)
        if len(summary) > 400:
            summary = summary[:399] + "…"
        refs: list[str] = []
        for item in items:
            refs.extend(item.evidence_refs)
            refs.extend(item.supporting_episode_ids)
        refs = sorted(set(refs))
        changed_files: list[str] = []
        for item in items:
            files = (item.applicability_scope or {}).get("changed_files") or []
            changed_files.extend(str(f) for f in files)
        scope: dict[str, Any] = {
            "source_task_ids": sorted({item.task_id for item in items if item.task_id}),
            "changed_files": sorted(set(changed_files)),
        }
        if existing is not None:
            prev_sources = set((existing.applicability_scope or {}).get("source_task_ids") or [])
            new_sources = set(scope["source_task_ids"])
            if new_sources and new_sources <= prev_sources:
                continue
            version = existing.version + 1
            history = [
                *existing.history,
                {
                    "from": existing.status.value,
                    "to": existing.status.value,
                    "reason": "consolidate-merge",
                    "at": stamp,
                    "version": version,
                },
            ]
            merged += 1
        else:
            version = 1
            history = []
        record = MemoryRecord(
            memory_id=memory_id,
            memory_type="semantic",
            source_run_id=items[0].source_run_id,
            task_id=items[0].task_id,
            task_family=family,
            content="\n".join(lessons),
            summary=summary,
            preconditions=[f"task_family={family}"],
            applicability_scope=scope,
            recommended_action="；".join(dict.fromkeys(lessons))[:240],
            observed_outcome="success",
            evidence_refs=refs or [f"{items[0].source_run_id}:hidden_ok=True"],
            supporting_episode_ids=[item.memory_id for item in items],
            evidence_status=EvidenceStatus.VERIFIED,
            status=EvidenceStatus.VERIFIED,
            confidence=min(0.95, round(0.6 + 0.1 * len(items), 2)),
            estimated_utility=float(len(items)),
            success_count=len(items),
            token_cost=sum(item.token_cost for item in items),
            created_at=existing.created_at if existing else stamp,
            updated_at=stamp,
            version=version,
            history=history,
        )
        store.put(record)
        promoted.append(memory_id)
    return {
        "promoted": promoted,
        "merged": merged,
        "eligible_episodes": len(episodes),
        "skipped": sum(
            1
            for r in store.all()
            if r.memory_type == "episodic" and not _has_success_evidence(r)
        ),
    }


def record_feedback(
    store: MemoryStore,
    memory_id: str,
    success: bool,
    *,
    reason: str = "",
    at: float | None = None,
) -> MemoryRecord | None:
    """记忆被使用后的结果反馈：成功加固，失败降权并转入 disputed/deprecated。"""
    record = store.get(memory_id)
    if record is None:
        return None
    stamp = _iso(at)
    if success:
        updated = record.model_copy(
            update={
                "success_count": record.success_count + 1,
                "estimated_utility": round(record.estimated_utility + 1.0, 3),
                "confidence": min(0.99, round(record.confidence + 0.05, 3)),
                "updated_at": stamp,
            }
        )
        if record.status is EvidenceStatus.DISPUTED:
            updated = transition(
                updated, EvidenceStatus.VERIFIED, reason=reason or "successful-reuse", at=stamp
            )
        return store.put(updated)

    updated = record.model_copy(
        update={
            "failure_count": record.failure_count + 1,
            "estimated_utility": round(record.estimated_utility - 1.0, 3),
            "confidence": max(0.05, round(record.confidence - 0.15, 3)),
            "counterexamples": [*record.counterexamples, reason or "failed-reuse"],
            "updated_at": stamp,
        }
    )
    if record.status is EvidenceStatus.VERIFIED:
        updated = transition(
            updated, EvidenceStatus.DISPUTED, reason=reason or "negative-transfer", at=stamp
        )
    elif record.status is EvidenceStatus.DISPUTED:
        updated = transition(
            updated, EvidenceStatus.DEPRECATED, reason=reason or "repeated-failure", at=stamp
        )
    elif record.status is EvidenceStatus.CANDIDATE:
        updated = updated.model_copy(update={"updated_at": stamp})
    return store.put(updated)


def mark_stale(
    store: MemoryStore,
    *,
    max_age_s: float,
    now: float | None = None,
    task_family: str = "",
) -> list[str]:
    """把超过时间窗的 verified/disputed 记忆降级为 deprecated。"""
    current = now if now is not None else datetime.now(timezone.utc).timestamp()
    downgraded: list[str] = []
    for record in store.all():
        if task_family and record.task_family != task_family:
            continue
        if record.status not in (EvidenceStatus.VERIFIED, EvidenceStatus.DISPUTED):
            continue
        ts = _updated_ts(record)
        if ts is None or current - ts > max_age_s:
            store.transition(record.memory_id, EvidenceStatus.DEPRECATED, "stale")
            downgraded.append(record.memory_id)
    return downgraded


def resolve_conflict(
    store: MemoryStore,
    winner_id: str,
    loser_id: str,
    *,
    reason: str = "spec-conflict",
    evidence_ref: str = "",
) -> tuple[MemoryRecord, MemoryRecord]:
    """冲突裁决：保留 winner，把 loser 降级（verified→deprecated / candidate→archived）。"""
    winner = store.get(winner_id)
    loser = store.get(loser_id)
    if winner is None or loser is None:
        raise KeyError("冲突记忆不存在")
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    winner = winner.model_copy(
        update={
            "conflict_count": winner.conflict_count + 1,
            "updated_at": stamp,
        }
    )
    if evidence_ref:
        winner = winner.model_copy(
            update={"evidence_refs": sorted(set([*winner.evidence_refs, evidence_ref]))}
        )
    winner = store.put(winner)
    loser = loser.model_copy(
        update={"conflict_count": loser.conflict_count + 1, "updated_at": stamp}
    )
    if loser.status is EvidenceStatus.CANDIDATE:
        loser = transition(loser, EvidenceStatus.ARCHIVED, reason=reason, at=stamp)
    elif loser.status in (EvidenceStatus.VERIFIED, EvidenceStatus.DISPUTED):
        loser = transition(loser, EvidenceStatus.DEPRECATED, reason=reason, at=stamp)
    loser = store.put(loser)
    return winner, loser

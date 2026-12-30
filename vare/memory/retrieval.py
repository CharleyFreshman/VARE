"""BM25 + Metadata 候选检索（P1-03）与适用性硬过滤（P0）。不引第三方依赖。"""

from __future__ import annotations

import math
import re
from collections import Counter
from datetime import datetime, timezone

from vare.memory.schemas import EvidenceStatus, MemoryRecord

_TOKEN = re.compile(r"[A-Za-z0-9_]+|[\u4e00-\u9fff]")


def tokenize(text: str) -> list[str]:
    return _TOKEN.findall((text or "").lower())


def _doc_text(record: MemoryRecord) -> str:
    return " ".join(
        [
            record.summary,
            record.content,
            record.task_family,
            " ".join(record.preconditions),
            record.recommended_action,
        ]
    )


class BM25:
    def __init__(self, docs: list[str], k1: float = 1.5, b: float = 0.75) -> None:
        self.k1 = k1
        self.b = b
        self.tokens = [tokenize(d) for d in docs]
        self.n = len(self.tokens)
        self.avgdl = sum(len(d) for d in self.tokens) / self.n if self.n else 0.0
        self.df: Counter[str] = Counter()
        for doc in self.tokens:
            self.df.update(set(doc))
        self.tf = [Counter(doc) for doc in self.tokens]

    def scores(self, query: str) -> list[float]:
        q = tokenize(query)
        out: list[float] = []
        for idx, counts in enumerate(self.tf):
            dl = len(self.tokens[idx]) or 0
            score = 0.0
            for term in q:
                freq = counts.get(term, 0)
                if not freq:
                    continue
                idf = math.log(1 + (self.n - self.df[term] + 0.5) / (self.df[term] + 0.5))
                denom = freq + self.k1 * (1 - self.b + self.b * dl / (self.avgdl or 1.0))
                score += idf * freq * (self.k1 + 1) / denom
            out.append(score)
        return out


def _updated_ts(record: MemoryRecord) -> float | None:
    raw = (record.updated_at or "").strip()
    if not raw:
        return None
    try:
        stamp = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return None
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=timezone.utc)
    return stamp.timestamp()


def applicable(
    record: MemoryRecord,
    *,
    task_family: str = "",
    agent_role: str = "",
    now: float | None = None,
    max_age_s: float | None = None,
    query: str = "",
    verified_only: bool = False,
    spec_version: str | None = None,
    min_confidence: float = 0.0,
) -> bool:
    """适用性硬过滤：状态、证据、角色、任务族、时间窗口与作用域条件。"""
    if record.status is EvidenceStatus.ARCHIVED:
        return False
    if verified_only:
        if record.status is not EvidenceStatus.VERIFIED or not record.evidence_refs:
            return False
    if record.confidence < min_confidence:
        return False
    if task_family and record.task_family != task_family:
        return False
    if agent_role:
        shared = record.visibility == "shared" and agent_role in record.allowed_roles
        if record.owner_agent != agent_role and not shared:
            return False
    if now is not None and max_age_s is not None:
        stamp = _updated_ts(record)
        if stamp is None or now - stamp > max_age_s:
            return False
    scope = record.applicability_scope or {}
    if now is not None:
        expires = scope.get("expires_at")
        if isinstance(expires, (int, float)) and now >= expires:
            return False
    if spec_version is not None:
        rec_spec = scope.get("spec_version")
        if rec_spec is not None and str(rec_spec) != str(spec_version):
            return False
    if query:
        low = query.lower()
        for term in scope.get("required_terms") or []:
            if str(term).lower() not in low:
                return False
        for term in scope.get("forbidden_terms") or []:
            if str(term).lower() in low:
                return False
    return True


def rank(
    records: list[MemoryRecord],
    query: str,
    *,
    k: int = 3,
    task_family: str = "",
    agent_role: str = "",
    now: float | None = None,
    max_age_s: float | None = None,
    verified_only: bool = False,
    spec_version: str | None = None,
    min_confidence: float = 0.0,
) -> list[tuple[MemoryRecord, float]]:
    """返回 (记录, 分数) 降序；先硬过滤再打分，task_family 匹配与 verified 状态给固定加成。"""
    active = [
        r
        for r in records
        if applicable(
            r,
            task_family=task_family,
            agent_role=agent_role,
            now=now,
            max_age_s=max_age_s,
            query=query,
            verified_only=verified_only,
            spec_version=spec_version,
            min_confidence=min_confidence,
        )
    ]
    if not active:
        return []
    bm25 = BM25([_doc_text(r) for r in active])
    base = bm25.scores(query)
    scored = []
    for record, score in zip(active, base):
        if task_family and record.task_family == task_family:
            score += 2.0
        if record.status is EvidenceStatus.VERIFIED:
            score += 0.5
        scored.append((record, score))
    scored.sort(key=lambda pair: (-pair[1], pair[0].memory_id))
    return [pair for pair in scored if pair[1] > 0][:k]

"""BM25 + Metadata 候选检索（P1-03）。不引第三方依赖。"""

from __future__ import annotations

import math
import re
from collections import Counter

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


def rank(
    records: list[MemoryRecord],
    query: str,
    *,
    k: int = 3,
    task_family: str = "",
) -> list[tuple[MemoryRecord, float]]:
    """返回 (记录, 分数) 降序；task_family 匹配与 verified 状态给固定加成。"""
    active = [r for r in records if r.status is not EvidenceStatus.ARCHIVED]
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

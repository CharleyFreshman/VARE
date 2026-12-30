"""Memory Controller：检索、注入、预算记账与写入（P1-04/05/06/07/08）。"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from vare.memory.episodic import extract_episode
from vare.memory.retrieval import rank
from vare.memory.schemas import MemoryRecord
from vare.memory.store import EvidenceStore, MemoryStore

DEFAULT_MAX_TOKENS = 400
MEMORY_HEADER = "【历史经验（来自以往任务，附适用条件；与当前任务无关时请忽略）】"


def default_token_estimator(text: str) -> int:
    """粗估 Token：约 4 字符 1 Token；实际注入成本以模型 usage 为准。"""
    return max(1, (len(text) + 3) // 4) if text else 0


@dataclass
class MemoryUsage:
    enabled: bool
    memory_ids: list[str] = field(default_factory=list)
    block: str = ""
    injected_chars: int = 0
    injected_tokens: int = 0
    skipped_over_budget: int = 0


class MemoryController:
    """No Memory 模式下（enabled=False）不读不写，行为与原生 VARE 完全一致。"""

    def __init__(
        self,
        store: MemoryStore,
        *,
        evidence: EvidenceStore | None = None,
        enabled: bool = True,
        top_k: int = 3,
        max_tokens: int = DEFAULT_MAX_TOKENS,
        token_estimator: Callable[[str], int] | None = None,
        agent_role: str = "planner",
        max_age_s: float | None = None,
        clock: Callable[[], float] | None = None,
        evidence_guided: bool = False,
        spec_version: str | None = None,
    ) -> None:
        self.store = store
        self.evidence = evidence
        self.enabled = enabled
        self.top_k = top_k
        self.max_tokens = max_tokens
        self.estimate = token_estimator or default_token_estimator
        self.agent_role = agent_role
        self.max_age_s = max_age_s
        self.clock = clock
        self.evidence_guided = evidence_guided
        self.spec_version = spec_version

    def _render_item(self, record: MemoryRecord) -> str:
        text = record.summary or record.content
        line = f"- [{record.memory_type}|{record.status.value}] {text}"
        if record.preconditions:
            line += f"（适用条件：{'; '.join(record.preconditions)}）"
        return line

    def retrieve(self, query: str, *, task_family: str = "") -> MemoryUsage:
        if not self.enabled:
            return MemoryUsage(enabled=False)
        now = None
        if self.max_age_s is not None:
            now = self.clock() if self.clock is not None else time.time()
        candidates = rank(
            self.store.all(),
            query,
            k=self.top_k * 3,
            task_family=task_family,
            agent_role=self.agent_role,
            now=now,
            max_age_s=self.max_age_s,
            verified_only=self.evidence_guided,
            spec_version=self.spec_version,
        )
        lines: list[str] = []
        ids: list[str] = []
        header_cost = self.estimate(MEMORY_HEADER + "\n")
        used = 0
        skipped = 0
        for record, _score in candidates:
            if len(ids) >= self.top_k:
                break
            item = self._render_item(record)
            cost = self.estimate(item + "\n")
            if header_cost + used + cost > self.max_tokens:
                skipped += 1
                continue
            lines.append(item)
            ids.append(record.memory_id)
            used += cost
        block = (MEMORY_HEADER + "\n" + "\n".join(lines)) if lines else ""
        return MemoryUsage(
            enabled=True,
            memory_ids=ids,
            block=block,
            injected_chars=len(block),
            injected_tokens=(header_cost + used) if lines else 0,
            skipped_over_budget=skipped,
        )

    def observe(
        self,
        log_dir: str | Path,
        *,
        outcome: dict[str, Any] | None = None,
        task_family: str = "",
        memory_id: str | None = None,
        changed_files: list[str] | None = None,
    ) -> MemoryRecord | None:
        """任务结束后由 Verifier 结果生成 candidate 级 Episodic 记忆并入库。"""
        if not self.enabled:
            return None
        record = extract_episode(
            log_dir,
            outcome=outcome,
            task_family=task_family,
            memory_id=memory_id,
            changed_files=changed_files,
        )
        if self.evidence is not None:
            self.evidence.save(
                record.memory_id,
                {
                    "memory_id": record.memory_id,
                    "source_run_id": record.source_run_id,
                    "outcome": outcome or {},
                    "evidence_refs": record.evidence_refs,
                },
            )
        return self.store.put(record)

    def on_outcome(self, memory_ids: list[str], success: bool, reason: str = "") -> None:
        """Evidence-Guided 模式下按执行结果更新被使用记忆的证据状态。"""
        if not self.enabled or not self.evidence_guided:
            return
        from vare.memory.consolidation import record_feedback

        for memory_id in memory_ids:
            record_feedback(self.store, memory_id, success, reason=reason)

    def snapshot(self, out_dir: str | Path) -> Path:
        return self.store.snapshot(out_dir)

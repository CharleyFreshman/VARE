"""VARE-CM 记忆层（W4）。第一阶段：schema、SQLite 存储、Episodic 抽取、BM25 检索与 Controller。"""

from vare.memory.applicability import detect_conflicts, is_applicable
from vare.memory.consolidation import consolidate, mark_stale, record_feedback, resolve_conflict
from vare.memory.controller import MemoryController, MemoryUsage
from vare.memory.schemas import (
    EvidenceStatus,
    MemoryRecord,
    MemoryType,
    Visibility,
    transition,
)
from vare.memory.store import EvidenceStore, MemoryStore

__all__ = [
    "EvidenceStatus",
    "EvidenceStore",
    "MemoryController",
    "MemoryRecord",
    "MemoryStore",
    "MemoryType",
    "MemoryUsage",
    "Visibility",
    "consolidate",
    "detect_conflicts",
    "is_applicable",
    "mark_stale",
    "record_feedback",
    "resolve_conflict",
    "transition",
]

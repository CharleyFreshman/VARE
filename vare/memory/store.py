"""SQLite 记忆存储 + JSON 证据存储（P1-01）。"""

from __future__ import annotations

import json
import re
import shutil
import sqlite3
from pathlib import Path
from typing import Any

from vare.memory.schemas import EvidenceStatus, MemoryRecord, transition

DDL = """
CREATE TABLE IF NOT EXISTS memories (
    memory_id TEXT PRIMARY KEY,
    memory_type TEXT NOT NULL,
    task_id TEXT NOT NULL DEFAULT '',
    task_family TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL,
    version INTEGER NOT NULL,
    updated_at TEXT NOT NULL,
    payload TEXT NOT NULL
)
"""

_SAFE = re.compile(r"[^A-Za-z0-9_.-]+")


class MemoryStore:
    """长期记忆的持久化层：一行一条 MemoryRecord（JSON payload + 常用过滤列）。"""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(self.path)
        self._conn.execute(DDL)
        self._conn.commit()

    def put(self, record: MemoryRecord) -> MemoryRecord:
        self._conn.execute(
            "INSERT INTO memories (memory_id, memory_type, task_id, task_family, status, version, updated_at, payload)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?)"
            " ON CONFLICT(memory_id) DO UPDATE SET"
            " memory_type=excluded.memory_type, task_id=excluded.task_id, task_family=excluded.task_family,"
            " status=excluded.status, version=excluded.version, updated_at=excluded.updated_at,"
            " payload=excluded.payload",
            (
                record.memory_id,
                record.memory_type,
                record.task_id,
                record.task_family,
                record.status.value,
                record.version,
                record.updated_at,
                record.to_json(),
            ),
        )
        self._conn.commit()
        return record

    def get(self, memory_id: str) -> MemoryRecord | None:
        row = self._conn.execute(
            "SELECT payload FROM memories WHERE memory_id = ?", (memory_id,)
        ).fetchone()
        return MemoryRecord.from_json(row[0]) if row else None

    def all(self) -> list[MemoryRecord]:
        rows = self._conn.execute("SELECT payload FROM memories ORDER BY memory_id").fetchall()
        return [MemoryRecord.from_json(r[0]) for r in rows]

    def list(
        self,
        *,
        task_family: str | None = None,
        memory_type: str | None = None,
        status: EvidenceStatus | str | None = None,
    ) -> list[MemoryRecord]:
        clauses: list[str] = []
        params: list[Any] = []
        if task_family is not None:
            clauses.append("task_family = ?")
            params.append(task_family)
        if memory_type is not None:
            clauses.append("memory_type = ?")
            params.append(memory_type)
        if status is not None:
            clauses.append("status = ?")
            params.append(status.value if isinstance(status, EvidenceStatus) else status)
        where = f" WHERE {' AND '.join(clauses)}" if clauses else ""
        rows = self._conn.execute(
            f"SELECT payload FROM memories{where} ORDER BY memory_id", params
        ).fetchall()
        return [MemoryRecord.from_json(r[0]) for r in rows]

    def transition(self, memory_id: str, to: EvidenceStatus, reason: str) -> MemoryRecord:
        record = self.get(memory_id)
        if record is None:
            raise KeyError(f"记忆不存在: {memory_id}")
        updated = transition(record, to, reason=reason)
        return self.put(updated)

    def close(self) -> None:
        self._conn.close()

    def __enter__(self) -> "MemoryStore":
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    def snapshot(self, out_dir: str | Path) -> Path:
        """把当前数据库拷到 out_dir/memory.db，返回快照路径。"""
        out = Path(out_dir)
        out.mkdir(parents=True, exist_ok=True)
        target = out / "memory.db"
        shutil.copy2(self.path, target)
        return target

    @classmethod
    def restore(cls, snapshot_dir: str | Path, target_path: str | Path) -> "MemoryStore":
        """从快照恢复到一个新的数据库路径（快照目录本身不被修改）。"""
        snapshot = Path(snapshot_dir) / "memory.db"
        if not snapshot.exists():
            raise FileNotFoundError(f"快照不存在: {snapshot}")
        target = Path(target_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(snapshot, target)
        return cls(target)


class EvidenceStore:
    """证据的 JSON 落盘：每条记忆/每次执行的原始证据单独成文件。"""

    def __init__(self, directory: str | Path) -> None:
        self.dir = Path(directory)
        self.dir.mkdir(parents=True, exist_ok=True)

    def _path(self, evidence_id: str) -> Path:
        safe = _SAFE.sub("_", evidence_id).strip("_") or "evidence"
        return self.dir / f"{safe}.json"

    def save(self, evidence_id: str, payload: dict[str, Any]) -> Path:
        path = self._path(evidence_id)
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return path

    def load(self, evidence_id: str) -> dict[str, Any]:
        path = self._path(evidence_id)
        if not path.exists():
            raise FileNotFoundError(f"证据不存在: {evidence_id}")
        return json.loads(path.read_text(encoding="utf-8"))

    def list_ids(self) -> list[str]:
        return sorted(p.stem for p in self.dir.glob("*.json"))

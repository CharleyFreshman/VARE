"""任务定义：任务目录 + 描述 + 公开测试 + 隐藏测试。"""

from __future__ import annotations

import json
from pathlib import Path

from pydantic import BaseModel, Field, ValidationError


class TaskError(RuntimeError):
    """任务定义缺失或非法。"""


class Task(BaseModel):
    id: str
    title: str = ""
    description: str
    difficulty: str = "easy"
    tags: list[str] = Field(default_factory=list)
    path: Path
    repo_subdir: str = "repo"
    hidden_subdir: str = "hidden_tests"

    @property
    def repo_dir(self) -> Path:
        return self.path / self.repo_subdir

    @property
    def hidden_dir(self) -> Path:
        return self.path / self.hidden_subdir

    @classmethod
    def load(cls, task_dir: Path) -> "Task":
        task_dir = Path(task_dir)
        meta_path = task_dir / "task.json"
        if not meta_path.exists():
            raise TaskError(f"缺少 task.json: {task_dir}")
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise TaskError(f"task.json 解析失败: {meta_path}: {exc}") from exc
        meta.setdefault("id", task_dir.name)
        meta["path"] = task_dir.resolve()
        try:
            task = cls(**meta)
        except ValidationError as exc:
            raise TaskError(f"任务字段非法: {meta_path}\n{exc}") from exc
        if not task.repo_dir.is_dir():
            raise TaskError(f"任务缺少初始代码目录 {task.repo_subdir}: {task_dir}")
        return task

    @classmethod
    def from_benchmark(cls, benchmark_dir: Path, task_id: str) -> "Task":
        task_dir = Path(benchmark_dir) / "tasks" / task_id
        if not task_dir.is_dir():
            raise TaskError(f"任务不存在: {task_dir}")
        return cls.load(task_dir)


def list_tasks(benchmark_dir: Path) -> list[str]:
    tasks_dir = Path(benchmark_dir) / "tasks"
    if not tasks_dir.is_dir():
        return []
    return sorted(p.name for p in tasks_dir.iterdir() if (p / "task.json").exists())


def load_manifest(benchmark_dir: Path) -> list[dict]:
    path = Path(benchmark_dir) / "manifest.json"
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise TaskError(f"manifest.json 解析失败: {path}: {exc}") from exc
    return list(data.get("tasks", []))


def select_tasks(
    benchmark_dir: Path,
    levels: set[str] | None = None,
    smoke: bool = False,
) -> list[str]:
    """按 manifest 的 level / smoke 标记选任务；无筛选条件时返回全部。"""
    benchmark_dir = Path(benchmark_dir)
    if levels is None and not smoke:
        return list_tasks(benchmark_dir)
    entries = load_manifest(benchmark_dir)
    if not entries:
        raise TaskError("缺少 manifest.json，无法按 level/smoke 筛选")
    picked = [
        e["id"]
        for e in entries
        if (levels is None or e.get("level") in levels) and (not smoke or e.get("smoke"))
    ]
    if not picked:
        raise TaskError(f"筛选后没有任务: levels={sorted(levels) if levels else None} smoke={smoke}")
    return picked

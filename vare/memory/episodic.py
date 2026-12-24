"""从 VARE 轨迹/结果抽取 Episodic Memory（P1-02）。"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from vare.memory.schemas import MemoryRecord
from vare.trace import read_trajectory


def _json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def _snippet(text: str, limit: int = 220) -> str:
    text = " ".join(str(text or "").split())
    return text if len(text) <= limit else text[:limit] + "…"


def extract_episode(
    log_dir: str | Path,
    *,
    outcome: dict[str, Any] | None = None,
    task_family: str = "",
    memory_id: str | None = None,
) -> MemoryRecord:
    """读 `logs/<run_id>/trajectory.jsonl` 与 `result.json`，产出一条 candidate 级经历。

    outcome 形如 {"public_ok": bool, "hidden_ok": bool, "success": bool}，来自 Verifier。
    """
    log_dir = Path(log_dir)
    traj_path = log_dir / "trajectory.jsonl"
    if not traj_path.exists():
        raise FileNotFoundError(f"缺少轨迹: {traj_path}")
    events = list(read_trajectory(traj_path))
    result = _json(log_dir / "result.json")
    start = next((e for e in events if e.get("type") == "run_start"), {})
    end = next((e for e in reversed(events) if e.get("type") == "run_end"), {})
    run_id = str(result.get("run_id") or start.get("run_id") or log_dir.name)
    task_id = str(result.get("task_id") or start.get("task_id") or "")
    goal = _snippet(start.get("goal") or "", 160)
    tools = [e.get("name", "") for e in events if e.get("type") == "tool"]
    steps = int(result.get("steps", end.get("steps", 0)) or 0)
    total_tokens = int((result.get("usage") or {}).get("total_tokens", 0) or 0)
    final_content = _snippet(result.get("final_content") or end.get("final_content") or "", 200)

    outcome = outcome or {}
    success = outcome.get("success")
    if success is None and "hidden_ok" in outcome:
        success = bool(outcome.get("public_ok", True) and outcome.get("hidden_ok"))
    observed = "success" if success else ("failure" if success is False else "unknown")

    refs = [f"{run_id}:trajectory.jsonl"]
    if "public_ok" in outcome:
        refs.append(f"{run_id}:public_ok={bool(outcome['public_ok'])}")
    if "hidden_ok" in outcome:
        refs.append(f"{run_id}:hidden_ok={bool(outcome['hidden_ok'])}")

    content = (
        f"任务 {task_id or '(unknown)'} | 结果 {observed} | 步数 {steps} | 工具调用 {len(tools)} | "
        f"Token {total_tokens}。目标：{goal}。收尾：{final_content or '（无）'}"
    )
    summary = f"{task_id or 'task'} {observed}：{goal}"
    return MemoryRecord(
        memory_id=memory_id or f"ep-{run_id}",
        memory_type="episodic",
        task_id=task_id,
        task_family=task_family,
        source_run_id=run_id,
        content=content,
        summary=summary,
        preconditions=[f"task_family={task_family}"] if task_family else [],
        observed_outcome=observed,
        evidence_refs=refs,
        estimated_utility=1.0 if success else 0.0,
        success_count=1 if success else 0,
        failure_count=1 if success is False else 0,
        token_cost=total_tokens,
    )

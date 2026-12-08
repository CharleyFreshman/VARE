"""任务结果与套件指标汇总。"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

from pydantic import BaseModel, Field


class TaskOutcome(BaseModel):
    task_id: str
    run_id: str
    success: bool = False
    public_ok: bool = False
    hidden_ok: bool = False
    stop_reason: str = ""
    steps: int = 0
    tool_calls: int = 0
    invalid_tool_calls: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    cost_usd: float = 0.0
    wall_clock_s: float = 0.0
    public_passed: int = 0
    public_failed: int = 0
    hidden_passed: int = 0
    hidden_failed: int = 0
    changed_files: list[str] = Field(default_factory=list)
    diff_lines: int = 0
    error: str | None = None


class SuiteReport(BaseModel):
    suite: str
    model: str
    started_at: str
    finished_at: str
    outcomes: list[TaskOutcome]
    metrics: dict[str, float] = Field(default_factory=dict)


def _safe_div(numerator: float, denominator: float) -> float:
    return round(numerator / denominator, 6) if denominator else 0.0


def summarize(outcomes: Iterable[TaskOutcome]) -> dict[str, float]:
    items = list(outcomes)
    total = len(items)
    success = sum(1 for o in items if o.success)
    tool_calls = sum(o.tool_calls for o in items)
    invalid = sum(o.invalid_tool_calls for o in items)
    tokens = sum(o.total_tokens for o in items)
    cost = sum(o.cost_usd for o in items)
    return {
        "task_count": total,
        "success_count": success,
        "success_rate": _safe_div(success, total),
        "public_pass_rate": _safe_div(sum(1 for o in items if o.public_ok), total),
        "hidden_pass_rate": _safe_div(sum(1 for o in items if o.hidden_ok), total),
        "tool_call_count": tool_calls,
        "invalid_call_rate": _safe_div(invalid, tool_calls),
        "tool_call_accuracy": _safe_div(tool_calls - invalid, tool_calls),
        "avg_steps": _safe_div(sum(o.steps for o in items), total),
        "avg_tool_calls": _safe_div(tool_calls, total),
        "total_tokens": tokens,
        "avg_tokens": _safe_div(tokens, total),
        "total_cost_usd": round(cost, 6),
        "avg_cost_usd": _safe_div(cost, total),
        "avg_wall_clock_s": _safe_div(sum(o.wall_clock_s for o in items), total),
        "success_per_1m_tokens": _safe_div(success, tokens / 1_000_000),
        "success_per_usd": _safe_div(success, cost),
    }


def build_report(
    suite: str, model: str, started_at: str, finished_at: str, outcomes: Iterable[TaskOutcome]
) -> SuiteReport:
    items = list(outcomes)
    return SuiteReport(
        suite=suite,
        model=model,
        started_at=started_at,
        finished_at=finished_at,
        outcomes=items,
        metrics=summarize(items),
    )


def write_report(report: SuiteReport, path: Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(report.model_dump(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return path

"""任务结果与套件指标汇总。"""

from __future__ import annotations

import json
import statistics
from pathlib import Path
from typing import Iterable

from pydantic import BaseModel, Field


class TaskOutcome(BaseModel):
    task_id: str
    run_id: str
    strategy: str = "direct"
    rounds: int = 1
    rolled_back: bool = False
    budget_steps_ceiling: int = 0
    budget_tokens_ceiling: int = 0
    budget_wall_clock_s_ceiling: float = 0.0
    budget_tokens_overrun: int = 0
    budget_wall_clock_s_overrun: float = 0.0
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


class RepeatSummary(BaseModel):
    """单任务多次重复的中位数与波动，用于报告配对对照。"""

    task_id: str
    runs: int
    success_count: int
    success_rate: float
    wall_clock_median_s: float
    wall_clock_std_s: float
    tokens_median: float
    tokens_std: float
    steps_median: float
    rounds_median: float


class SuiteReport(BaseModel):
    suite: str
    model: str
    started_at: str
    finished_at: str
    outcomes: list[TaskOutcome]
    strategy: str = "direct"
    repeat: int = 1
    per_task: list[RepeatSummary] = Field(default_factory=list)
    metrics: dict[str, float] = Field(default_factory=dict)


def _safe_div(numerator: float, denominator: float) -> float:
    return round(numerator / denominator, 6) if denominator else 0.0


def _median(values: list[float]) -> float:
    return round(statistics.median(values), 3) if values else 0.0


def _std(values: list[float]) -> float:
    return round(statistics.pstdev(values), 3) if len(values) > 1 else 0.0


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
        "total_wall_clock_s": round(sum(o.wall_clock_s for o in items), 1),
        "budget_tokens_ceiling": sum(o.budget_tokens_ceiling for o in items),
        "budget_wall_clock_s_ceiling": round(sum(o.budget_wall_clock_s_ceiling for o in items), 1),
        "budget_tokens_overrun": sum(o.budget_tokens_overrun for o in items),
        "budget_wall_clock_s_overrun": round(sum(o.budget_wall_clock_s_overrun for o in items), 1),
        "budget_overrun_tasks": sum(1 for o in items if o.budget_tokens_overrun > 0),
        "harness_error_tasks": sum(1 for o in items if o.stop_reason == "harness_error"),
        "success_per_1m_tokens": _safe_div(success, tokens / 1_000_000),
        "success_per_usd": _safe_div(success, cost),
    }


def summarize_repeats(outcomes: Iterable[TaskOutcome]) -> list[RepeatSummary]:
    groups: dict[str, list[TaskOutcome]] = {}
    for item in outcomes:
        groups.setdefault(item.task_id, []).append(item)
    summaries = []
    for task_id, items in groups.items():
        success = sum(1 for o in items if o.success)
        summaries.append(
            RepeatSummary(
                task_id=task_id,
                runs=len(items),
                success_count=success,
                success_rate=_safe_div(success, len(items)),
                wall_clock_median_s=_median([o.wall_clock_s for o in items]),
                wall_clock_std_s=_std([o.wall_clock_s for o in items]),
                tokens_median=_median([float(o.total_tokens) for o in items]),
                tokens_std=_std([float(o.total_tokens) for o in items]),
                steps_median=_median([float(o.steps) for o in items]),
                rounds_median=_median([float(o.rounds) for o in items]),
            )
        )
    return summaries


def repeat_metrics(per_task: list[RepeatSummary]) -> dict[str, float]:
    """跨任务汇总：成功率均值/中位数/标准差，时长与 Token 的典型值与重复内波动。"""
    if not per_task:
        return {}
    rates = [t.success_rate for t in per_task]
    return {
        "task_count": len(per_task),
        "run_count": sum(t.runs for t in per_task),
        "success_rate_mean": round(statistics.fmean(rates), 6),
        "success_rate_median": _median(rates),
        "success_rate_std": _std(rates),
        "wall_clock_median_s": _median([t.wall_clock_median_s for t in per_task]),
        "wall_clock_within_task_std_s": round(
            statistics.fmean([t.wall_clock_std_s for t in per_task]), 3
        ),
        "tokens_median": _median([t.tokens_median for t in per_task]),
        "tokens_within_task_std": round(
            statistics.fmean([t.tokens_std for t in per_task]), 1
        ),
        "rounds_median": _median([t.rounds_median for t in per_task]),
    }


def build_report(
    suite: str,
    model: str,
    started_at: str,
    finished_at: str,
    outcomes: Iterable[TaskOutcome],
    strategy: str = "direct",
    repeat: int = 1,
) -> SuiteReport:
    items = list(outcomes)
    per_task = summarize_repeats(items)
    metrics = summarize(items)
    if repeat > 1:
        metrics.update(repeat_metrics(per_task))
    return SuiteReport(
        suite=suite,
        model=model,
        started_at=started_at,
        finished_at=finished_at,
        outcomes=items,
        strategy=strategy,
        repeat=repeat,
        per_task=per_task,
        metrics=metrics,
    )


def write_report(report: SuiteReport, path: Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(report.model_dump(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return path

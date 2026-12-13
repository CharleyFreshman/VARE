"""轨迹数据管线：logs/ + experiments/ → SFT 数据集。

清洗（丢弃无工具调用 / harness 异常 / 完全无效的轨迹）→ 去重（同任务完全相同的消息序列）
→ 质量标注（success / partial / failure）→ 按任务哈希划分 train/val/test（同一任务不跨划分）。
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from vare.agent.loop import DEFAULT_SYSTEM_PROMPT
from vare.trace import read_trajectory

DROP_STOP_REASONS = {"harness_error"}
# 闭环轨迹必须同时出现「改」与「跑测试」：只读型成功轨迹教不出落盘行为
CLOSED_LOOP_TOOLS = frozenset({"edit_file", "run_tests"})


@dataclass
class Sample:
    sample_id: str
    task_id: str
    run_id: str
    model: str
    strategy: str
    quality: str
    messages: list[dict[str, Any]]
    stats: dict[str, Any] = field(default_factory=dict)
    split: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "sample_id": self.sample_id,
            "task_id": self.task_id,
            "run_id": self.run_id,
            "model": self.model,
            "strategy": self.strategy,
            "quality": self.quality,
            "split": self.split,
            **self.stats,
            "messages": self.messages,
        }


def index_outcomes(experiments_dir: Path) -> dict[str, dict[str, Any]]:
    """run_id → 任务结果（来自各次 evaluate 的 report.json，兼容矩阵的多层子目录）。"""
    index: dict[str, dict[str, Any]] = {}
    for report in sorted(Path(experiments_dir).rglob("report.json")):
        try:
            data = json.loads(report.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        for item in data.get("outcomes", []):
            run_id = item.get("run_id")
            if run_id:
                index[run_id] = item
    return index


def _messages_from_events(
    events: list[dict[str, Any]], goal: str, system_prompt: str = DEFAULT_SYSTEM_PROMPT
) -> list[dict[str, Any]]:
    """按事件流还原 chat 消息；tool 结果按同 step 内调用顺序与 tool_call_id 对齐。"""
    messages: list[dict[str, Any]] = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": goal},
    ]
    pending: list[dict[str, Any]] = []  # 当前 step 尚未配对结果的 tool_call
    for ev in events:
        kind = ev.get("type")
        if kind == "assistant":
            content = (ev.get("content") or "").strip()
            calls = ev.get("tool_calls") or []
            if not content and not calls:
                continue
            msg: dict[str, Any] = {"role": "assistant", "content": content}
            if calls:
                msg["tool_calls"] = [
                    {
                        "id": c.get("id") or f"call_{i}",
                        "type": "function",
                        "function": {
                            "name": c.get("name"),
                            "arguments": c.get("raw_arguments")
                            or json.dumps(c.get("arguments") or {}, ensure_ascii=False),
                        },
                    }
                    for i, c in enumerate(calls)
                ]
                pending = list(calls)
            messages.append(msg)
        elif kind == "tool":
            if not pending:
                continue
            call = pending.pop(0)
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": call.get("id") or "call_0",
                    "name": ev.get("name"),
                    "content": (ev.get("observation") or "").strip(),
                }
            )
    return messages


def _quality(outcome: dict[str, Any] | None) -> str:
    if not outcome:
        return "unknown"
    if outcome.get("success"):
        return "success"
    if outcome.get("public_ok") and not outcome.get("hidden_ok"):
        return "partial"
    return "failure"


def _dedupe_key(sample: Sample) -> str:
    payload = json.dumps(sample.messages, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(f"{sample.task_id}\n{payload}".encode()).hexdigest()


def assign_split(task_id: str, seed: int, train: float = 0.7, val: float = 0.15) -> str:
    """按任务哈希定划分，保证同一任务不跨集合。"""
    bucket = int(hashlib.sha256(f"{seed}:{task_id}".encode()).hexdigest()[:8], 16) % 1000
    if bucket < train * 1000:
        return "train"
    if bucket < (train + val) * 1000:
        return "val"
    return "test"


def _tool_names(messages: list[dict[str, Any]]) -> set[str]:
    return {
        call["function"]["name"]
        for msg in messages
        for call in msg.get("tool_calls") or ()
        if call.get("function", {}).get("name")
    }


def load_samples(
    logs_dir: Path,
    experiments_dir: Path | None = None,
    *,
    seed: int = 0,
    train: float = 0.7,
    val: float = 0.15,
    max_steps: int = 0,
    closed_loop: bool = False,
    task_prefix: str = "",
) -> tuple[list[Sample], dict[str, Any]]:
    logs_dir = Path(logs_dir)
    outcomes = index_outcomes(experiments_dir) if experiments_dir else {}
    dropped = Counter()
    samples: list[Sample] = []
    seen: set[str] = set()

    for run_dir in sorted(p for p in logs_dir.iterdir() if p.is_dir()):
        traj = run_dir / "trajectory.jsonl"
        if not traj.is_file():
            dropped["no_trajectory"] += 1
            continue
        events = list(read_trajectory(traj))
        start = next((e for e in events if e.get("type") == "run_start"), None)
        end = next((e for e in reversed(events) if e.get("type") == "run_end"), None)
        if not start or not end:
            dropped["incomplete_run"] += 1
            continue
        task_id = start.get("task_id") or run_dir.name.split("-")[0]
        if task_prefix and not task_id.startswith(task_prefix):
            dropped["task_prefix"] += 1
            continue
        if end.get("stop_reason") in DROP_STOP_REASONS:
            dropped["harness_error"] += 1
            continue
        if not end.get("tool_calls"):
            dropped["no_tool_calls"] += 1
            continue
        if end.get("tool_calls") == end.get("invalid_tool_calls"):
            dropped["all_invalid_calls"] += 1
            continue

        messages = _messages_from_events(
            events,
            start.get("goal") or "",
            start.get("system_prompt") or DEFAULT_SYSTEM_PROMPT,
        )
        if not any(m.get("role") == "tool" for m in messages):
            dropped["no_tool_result"] += 1
            continue
        if max_steps and (end.get("steps") or 0) > max_steps:
            dropped["too_many_steps"] += 1
            continue
        if closed_loop and not CLOSED_LOOP_TOOLS <= _tool_names(messages):
            dropped["not_closed_loop"] += 1
            continue

        run_id = run_dir.name
        outcome = outcomes.get(run_id)
        sample = Sample(
            sample_id=run_id,
            task_id=task_id,
            run_id=run_id,
            model=start.get("model") or "",
            strategy=(outcome or {}).get("strategy", ""),
            quality=_quality(outcome),
            messages=messages,
            stats={
                "steps": end.get("steps"),
                "tool_calls": end.get("tool_calls"),
                "invalid_tool_calls": end.get("invalid_tool_calls"),
                "total_tokens": (end.get("usage") or {}).get("total_tokens"),
                "success": (outcome or {}).get("success"),
                "public_ok": (outcome or {}).get("public_ok"),
                "hidden_ok": (outcome or {}).get("hidden_ok"),
                "stop_reason": end.get("stop_reason"),
            },
        )
        key = _dedupe_key(sample)
        if key in seen:
            dropped["duplicate"] += 1
            continue
        seen.add(key)
        sample.split = assign_split(sample.task_id, seed, train, val)
        samples.append(sample)

    stats = {
        "runs_scanned": sum(1 for p in logs_dir.iterdir() if p.is_dir()),
        "samples": len(samples),
        "dropped": dict(dropped),
        "quality": dict(Counter(s.quality for s in samples)),
        "split_samples": dict(Counter(s.split for s in samples)),
        "split_tasks": {
            name: sorted({s.task_id for s in samples if s.split == name})
            for name in ("train", "val", "test")
        },
        "avg_steps": round(sum(s.stats.get("steps") or 0 for s in samples) / max(len(samples), 1), 2),
        "avg_tokens": round(
            sum(s.stats.get("total_tokens") or 0 for s in samples) / max(len(samples), 1), 1
        ),
    }
    return samples, stats


def write_dataset(samples: list[Sample], stats: dict[str, Any], out_dir: Path) -> dict[str, Path]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    paths: dict[str, Path] = {}
    targets = {"all": samples}
    for split in ("train", "val", "test"):
        targets[split] = [s for s in samples if s.split == split]
    for name, items in targets.items():
        path = out_dir / ("dataset.jsonl" if name == "all" else f"{name}.jsonl")
        with path.open("w", encoding="utf-8") as fh:
            for sample in items:
                fh.write(json.dumps(sample.to_dict(), ensure_ascii=False) + "\n")
        paths[name] = path
    stats_path = out_dir / "stats.json"
    stats_path.write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
    paths["stats"] = stats_path
    return paths

"""单步修复评测：给定缺陷文件全文，模型输出完整修复文件，按公开测试通过率打分。

与多轮 Agent 评测解耦，用来单独衡量 GRPO 训练的那项能力（一次输出把文件改对）。
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

from vare.train.grpo import PROMPT, ensure_pytest, extract_code, load_step_tasks, score_code


def run(cfg, benchmark_dir: Path, task_ids: list[str] | None = None, repeat: int = 1,
        out_dir: Path | None = None, client=None) -> dict[str, Any]:
    from vare.agent.model import ModelClient

    ensure_pytest()
    tasks = load_step_tasks(Path(benchmark_dir), task_ids)
    if client is None:
        with ModelClient(cfg) as owned:
            return _collect(cfg, tasks, repeat, out_dir, owned)
    return _collect(cfg, tasks, repeat, out_dir, client)


def _collect(cfg, tasks, repeat: int, out_dir: Path | None, client) -> dict[str, Any]:
    from vare.agent.schemas import Message

    rows: list[dict[str, Any]] = []
    for task in tasks:
        for _ in range(repeat):
            prompt = PROMPT.format(
                description=task.description,
                name=task.impl_name,
                code=task.files[task.impl_name],
            )
            started = time.time()
            response = client.chat([Message(role="user", content=prompt)], None)
            text = response.message.content or ""
            code = extract_code(text)
            diag: dict[str, Any] = {}
            score = (
                score_code(task.files, task.tests, task.impl_name, code, diag=diag) if code else 0.0
            )
            rows.append(
                {
                    "task_id": task.task_id,
                    "score": score,
                    "code_found": code is not None,
                    "text_head": text[:200],
                    "tokens": (response.usage.total_tokens if response.usage else 0),
                    "wall_s": round(time.time() - started, 2),
                    "pytest_rc": diag.get("rc"),
                    "passed": diag.get("passed"),
                    "failed": diag.get("failed"),
                }
            )
    total = len(rows)
    passed = sum(1 for r in rows if r["score"] >= 1.0)
    summary = {
        "model": cfg.model.name,
        "tasks": len(tasks),
        "runs": total,
        "pass_rate": round(passed / total, 4) if total else 0.0,
        "mean_score": round(sum(r["score"] for r in rows) / total, 4) if total else 0.0,
        "code_rate": round(sum(1 for r in rows if r["code_found"]) / total, 4) if total else 0.0,
        "tokens": sum(r["tokens"] for r in rows),
        "wall_s": round(sum(r["wall_s"] for r in rows), 1),
        "outcomes": rows,
    }
    if out_dir:
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "report.json").write_text(
            json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    return summary

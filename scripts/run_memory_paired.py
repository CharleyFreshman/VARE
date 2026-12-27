"""留出集记忆配对实验：先跑构建集写入记忆，再对留出集做 No Memory vs Memory 配对。

用法：
    python scripts/run_memory_paired.py -c configs/memory.yaml
    python scripts/run_memory_paired.py -c configs/memory.yaml --repeat 2 --memory-top-k 3
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from vare.config import Config
from vare.memory.controller import MemoryController
from vare.memory.store import EvidenceStore, MemoryStore
from vare.runner.harness import run_task
from vare.runner.task import Task


class RecordingController(MemoryController):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.last = None

    def retrieve(self, query: str, *, task_family: str = ""):
        self.last = super().retrieve(query, task_family=task_family)
        return self.last


def _outcome_dict(outcome) -> dict:
    return {
        "task_id": outcome.task_id,
        "run_id": outcome.run_id,
        "success": outcome.success,
        "public_ok": outcome.public_ok,
        "hidden_ok": outcome.hidden_ok,
        "steps": outcome.steps,
        "tool_calls": outcome.tool_calls,
        "total_tokens": outcome.total_tokens,
        "wall_clock_s": outcome.wall_clock_s,
        "stop_reason": outcome.stop_reason,
        "error": outcome.error,
    }


def _memory_meta(ctrl: RecordingController) -> dict:
    usage = ctrl.last
    if usage is None:
        return {"memory_ids": [], "injected_tokens": 0, "injected_chars": 0, "hit": False}
    return {
        "memory_ids": list(usage.memory_ids),
        "injected_tokens": usage.injected_tokens,
        "injected_chars": usage.injected_chars,
        "hit": bool(usage.memory_ids),
    }


def _split_tasks(benchmark: Path) -> dict[str, list[str]]:
    manifest = json.loads((benchmark / "manifest.json").read_text(encoding="utf-8"))
    splits: dict[str, list[str]] = {}
    for entry in manifest["tasks"]:
        splits.setdefault(entry.get("split", "construction"), []).append(entry["id"])
    return splits


def main() -> int:
    parser = argparse.ArgumentParser(description="留出集记忆配对实验")
    parser.add_argument("-c", "--config", default="configs/memory.yaml")
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument("--memory-top-k", type=int, default=3)
    parser.add_argument("--max-age-s", type=float, default=None)
    args = parser.parse_args()

    cfg = Config.load(args.config)
    benchmark = cfg.resolve(cfg.runner.benchmark_dir)
    splits = _split_tasks(benchmark)
    build_ids = splits.get("construction", [])
    holdout_ids = splits.get("holdout", [])
    if not build_ids or not holdout_ids:
        print("[paired] manifest 需同时包含 construction 与 holdout 任务", file=sys.stderr)
        return 2

    stamp = time.strftime("%Y%m%d-%H%M%S")
    exp_dir = cfg.resolve(cfg.runner.experiments_dir) / f"{stamp}-memory-paired"
    exp_dir.mkdir(parents=True, exist_ok=True)
    evidence_dir = exp_dir / "evidence"
    build_db = exp_dir / "construction.db"
    runs_dir = exp_dir / "runs"
    runs_dir.mkdir(exist_ok=True)

    print(f"[paired] config={cfg.model.name} build={build_ids} holdout={holdout_ids}", flush=True)
    print(f"[paired] experiments={exp_dir}", flush=True)

    construction = []
    with MemoryStore(build_db) as store:
        ctrl = RecordingController(
            store,
            evidence=EvidenceStore(evidence_dir),
            top_k=args.memory_top_k,
            max_age_s=args.max_age_s,
        )
        for task_id in build_ids:
            task = Task.load(benchmark / "tasks" / task_id)
            outcome = run_task(cfg, task, memory=ctrl)
            row = _outcome_dict(outcome)
            row["memory"] = _memory_meta(ctrl)
            construction.append(row)
            print(
                f"build  {task_id:<26} ok={int(outcome.success)} pub={int(outcome.public_ok)} "
                f"hid={int(outcome.hidden_ok)} steps={outcome.steps} tok={outcome.total_tokens} "
                f"mem_hit={int(row['memory']['hit'])}",
                flush=True,
            )
        snapshot = ctrl.snapshot(exp_dir / "memory_snapshot")

    pairs = []
    for task_id in holdout_ids:
        task = Task.load(benchmark / "tasks" / task_id)
        for rep in range(1, max(1, args.repeat) + 1):
            # Memory arm：每题都从构建结束时的同一记忆快照恢复，避免顺序污染
            mem_db = MemoryStore.restore(snapshot.parent, runs_dir / f"{task_id}-r{rep}-mem.db")
            try:
                mem_ctrl = RecordingController(
                    mem_db,
                    evidence=EvidenceStore(evidence_dir),
                    top_k=args.memory_top_k,
                    max_age_s=args.max_age_s,
                )
                mem_outcome = run_task(cfg, task, memory=mem_ctrl)
                mem_meta = _memory_meta(mem_ctrl)
            finally:
                mem_db.close()
            # No Memory arm：空库 + 不读不写
            nomem_db = MemoryStore(runs_dir / f"{task_id}-r{rep}-nomem.db")
            try:
                nomem_ctrl = RecordingController(nomem_db, enabled=False)
                nomem_outcome = run_task(cfg, task, memory=nomem_ctrl)
            finally:
                nomem_db.close()
            pair = {
                "task_id": task_id,
                "repeat": rep,
                "memory": {**_outcome_dict(mem_outcome), **_memory_meta(mem_ctrl)},
                "no_memory": _outcome_dict(nomem_outcome),
                "delta_success": int(mem_outcome.success) - int(nomem_outcome.success),
                "delta_tokens": mem_outcome.total_tokens - nomem_outcome.total_tokens,
                "delta_wall_clock_s": round(
                    mem_outcome.wall_clock_s - nomem_outcome.wall_clock_s, 3
                ),
            }
            pairs.append(pair)
            print(
                f"holdout {task_id:<26} r{rep} mem={int(mem_outcome.success)} "
                f"nomem={int(nomem_outcome.success)} delta={pair['delta_success']:+d} "
                f"hit={int(mem_meta['hit'])} inj_tok={mem_meta['injected_tokens']}",
                flush=True,
            )

    n = len(pairs)
    mem_rate = sum(p["memory"]["success"] for p in pairs) / n
    nomem_rate = sum(p["no_memory"]["success"] for p in pairs) / n
    summary = {
        "n_pairs": n,
        "success_rate_memory": mem_rate,
        "success_rate_no_memory": nomem_rate,
        "success_gain": round(mem_rate - nomem_rate, 4),
        "wins": sum(1 for p in pairs if p["delta_success"] > 0),
        "losses": sum(1 for p in pairs if p["delta_success"] < 0),
        "ties": sum(1 for p in pairs if p["delta_success"] == 0),
        "memory_hit_rate": sum(1 for p in pairs if p["memory"]["hit"]) / n,
        "avg_delta_tokens": sum(p["delta_tokens"] for p in pairs) / n,
        "avg_delta_wall_clock_s": sum(p["delta_wall_clock_s"] for p in pairs) / n,
    }
    report = {
        "protocol": {
            "model": cfg.model.name,
            "temperature": cfg.model.temperature,
            "max_steps": cfg.agent.max_steps,
            "token_budget": cfg.agent.token_budget,
            "memory_top_k": args.memory_top_k,
            "memory_max_age_s": args.max_age_s,
            "repeat": args.repeat,
            "construction_tasks": build_ids,
            "holdout_tasks": holdout_ids,
            "arms": {
                "no_memory": "空库 + MemoryController(enabled=False)，不读不写",
                "memory": "构建集写入后的记忆快照，每题从同一快照恢复，可读可写",
            },
            "pairing": "每个留出题在同一 repeat 内先 memory 后 no_memory，同模型/预算/温度",
            "started_at": stamp,
            "finished_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        },
        "construction": construction,
        "pairs": pairs,
        "summary": summary,
        "snapshot": str(snapshot),
    }
    out_path = exp_dir / "report.json"
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\n配对汇总")
    for key, value in summary.items():
        print(f"{key:<24} {value}")
    print(f"\n报告 {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

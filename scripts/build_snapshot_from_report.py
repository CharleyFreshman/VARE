"""从已有 direct 基线实验报告离线重建构建集记忆快照（复用真实轨迹，不再调用模型）。

用法：
    python scripts/build_snapshot_from_report.py --report experiments/<...>/report.json \
        --config configs/memory.yaml --out experiments/snapshots-next
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from vare.config import Config
from vare.memory.consolidation import consolidate
from vare.memory.episodic import extract_episode
from vare.memory.store import MemoryStore
from vare.runner.task import Task


def _clean_changed(raw: list[str]) -> list[str]:
    paths = []
    for item in raw or []:
        parts = str(item).split()
        if parts:
            paths.append(parts[-1])
    return sorted(set(paths))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", nargs="+", required=True)
    parser.add_argument("--config", default="configs/memory.yaml")
    parser.add_argument("--out", required=True)
    parser.add_argument("--repeat-index", type=int, default=0)
    args = parser.parse_args()

    cfg = Config.load(args.config)
    benchmark = cfg.resolve(cfg.runner.benchmark_dir)
    manifest = json.loads((benchmark / "manifest.json").read_text(encoding="utf-8"))
    splits: dict[str, list[str]] = {}
    for entry in manifest["tasks"]:
        splits.setdefault(entry["split"], []).append(entry["id"])
    build_ids = splits.get("construction", [])
    families = {e["id"]: e["family"] for e in manifest["tasks"]}

    outcomes: list[dict] = []
    for path in args.report:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        outcomes.extend(data.get("outcomes", []))
    by_task: dict[str, list[dict]] = {}
    for outcome in outcomes:
        by_task.setdefault(outcome["task_id"], []).append(outcome)

    out_dir = cfg.resolve(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    logs_dir = cfg.resolve(cfg.runner.logs_dir)
    rows = []
    with MemoryStore(out_dir / "construction.db") as store:
        for task_id in build_ids:
            runs = by_task.get(task_id, [])
            if len(runs) <= args.repeat_index:
                print(f"[build] 缺少运行记录: {task_id}", file=sys.stderr)
                return 2
            outcome = runs[args.repeat_index]
            run_id = outcome["run_id"]
            log_dir = logs_dir / run_id
            if not (log_dir / "trajectory.jsonl").exists():
                print(f"[build] 缺少轨迹: {log_dir}", file=sys.stderr)
                return 2
            task = Task.load(benchmark / "tasks" / task_id)
            family = families.get(task_id) or (task.tags[0] if task.tags else "")
            record = extract_episode(
                log_dir,
                outcome={
                    "success": outcome["success"],
                    "public_ok": outcome["public_ok"],
                    "hidden_ok": outcome["hidden_ok"],
                    "total_tokens": outcome["total_tokens"],
                },
                task_family=family,
                memory_id=f"ep-{run_id}",
                changed_files=_clean_changed(outcome.get("changed_files", [])),
            )
            store.put(record)
            rows.append(
                {
                    "task_id": task_id,
                    "run_id": run_id,
                    "success": outcome["success"],
                    "step": args.repeat_index,
                    "memory_id": record.memory_id,
                }
            )
            print(f"build {task_id:<28} ok={int(outcome['success'])} ep={record.memory_id}", flush=True)
        raw_snapshot = store.snapshot(out_dir / "raw_snapshot")

    guided_store = MemoryStore.restore(raw_snapshot.parent, out_dir / "guided.db")
    try:
        consolidation = consolidate(guided_store)
        guided_snapshot = guided_store.snapshot(out_dir / "guided_snapshot")
    finally:
        guided_store.close()
    (out_dir / "consolidation.json").write_text(
        json.dumps(consolidation, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    meta = {
        "source_reports": args.report,
        "repeat_index": args.repeat_index,
        "construction": rows,
        "consolidation": consolidation,
        "snapshot_dir": str(out_dir),
        "raw_snapshot": str(raw_snapshot),
        "guided_snapshot": str(guided_snapshot),
    }
    (out_dir / "build_summary.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"predicted={len(rows)} consolidated={consolidation['promoted']} snapshots={out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

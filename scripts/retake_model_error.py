"""重跑 pairs.jsonl 中 stop_reason=model_error 的臂（API 基础设施故障，不计入实验结果）。

用法：
    python scripts/retake_model_error.py --dir experiments/<exp> --snapshot experiments/20261227-snapshots-from-baseline
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from run_memory_paired import _run_arm  # noqa: E402
from vare.config import Config  # noqa: E402
from vare.runner.task import Task  # noqa: E402

ARMS = ("no_memory", "evidence_guided", "family_gated")


def main() -> int:
    parser = argparse.ArgumentParser(description="重测 model_error 臂")
    parser.add_argument("--dir", required=True, help="含 pairs.jsonl 的实验目录")
    parser.add_argument("--snapshot", default="experiments/20261227-snapshots-from-baseline")
    parser.add_argument("-c", "--config", default="configs/memory.yaml")
    args = parser.parse_args()

    cfg = Config.load(args.config)
    benchmark = cfg.resolve(cfg.runner.benchmark_dir)
    exp = Path(cfg.resolve(args.dir))
    pairs_path = exp / "pairs.jsonl"
    rows = [json.loads(l) for l in pairs_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    snap_root = Path(cfg.resolve(args.snapshot))
    ns = SimpleNamespace(memory_top_k=3, max_age_s=None, model_error_retries=2,
                         gate_families="state-machine,contract")

    fixed = 0
    for row in rows:
        for arm in ARMS:
            cell = row.get(arm)
            if not (isinstance(cell, dict) and cell.get("stop_reason") == "model_error"):
                continue
            snapshot = None
            if arm != "no_memory":
                sub = "guided_snapshot" if arm in ("evidence_guided", "family_gated") else "raw_snapshot"
                snapshot = snap_root / sub / "memory.db"
            task = Task.load(benchmark / "tasks" / row["task_id"])
            new = _run_arm(cfg, task, arm, snapshot, exp / "runs", exp / "evidence", ns, row["repeat"])
            print(f"retake {row['task_id']} r{row['repeat']} {arm}: "
                  f"{cell.get('stop_reason')} -> {new['stop_reason']} ok={int(new['success'])} tok={new['total_tokens']}",
                  flush=True)
            row[arm] = new
            fixed += 1

    if fixed:
        pairs_path.write_text(
            "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8"
        )
    print(f"fixed {fixed} arms in {pairs_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

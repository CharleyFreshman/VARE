"""合并分片的三臂配对实验报告并重算汇总。"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("run_memory_paired", ROOT / "scripts" / "run_memory_paired.py")
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--reports", nargs="+", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--build-summary", default=None)
    args = parser.parse_args()

    reports = [json.loads(Path(p).read_text(encoding="utf-8")) for p in args.reports]
    arms = list(reports[0]["protocol"].get("arms", []))
    if isinstance(reports[0]["protocol"].get("arms"), dict):
        arms = list(reports[0]["protocol"]["arms"].keys())
    pairs = []
    seen = set()
    for report in reports:
        for pair in report.get("pairs", []):
            key = (pair["task_id"], pair["repeat"])
            if key in seen:
                continue
            seen.add(key)
            pairs.append(pair)
    pairs.sort(key=lambda p: (p["task_id"], p["repeat"]))
    arms = [a for a in arms if any(a in p for p in pairs)]  # protocol 是模板，以实际跑过的臂为准
    bad = [
        f"{p['task_id']} r{p['repeat']} {arm}"
        for p in pairs
        for arm in arms
        if isinstance(p.get(arm), dict) and p[arm].get("stop_reason") == "model_error"
    ]
    if bad:
        print(
            f"ERROR: {len(bad)} 个 model_error 臂混入（基础设施故障，非实验结果），"
            f"先运行 scripts/retake_model_error.py 重测再合并: {bad}",
            file=sys.stderr,
        )
        return 2
    summary = {"arms": {}, "comparisons": {}}
    for arm in arms:
        rows = [p[arm] for p in pairs if arm in p]
        if rows:
            summary["arms"][arm] = MOD._aggregate(rows)
    if "no_memory" in arms:
        for arm in arms:
            if arm != "no_memory":
                summary["comparisons"][f"{arm}_vs_no_memory"] = MOD._compare(pairs, arm, "no_memory")
    if "raw_episodic" in arms and "evidence_guided" in arms:
        summary["comparisons"]["evidence_guided_vs_raw_episodic"] = MOD._compare(
            pairs, "evidence_guided", "raw_episodic"
        )

    protocol = dict(reports[0].get("protocol", {}))
    holdout_all: list[str] = []
    for report in reports:
        for tid in report.get("protocol", {}).get("holdout_tasks", []):
            if tid not in holdout_all:
                holdout_all.append(tid)
    if holdout_all:
        protocol["holdout_tasks"] = sorted(holdout_all)
    protocol["shards"] = [r["protocol"].get("finished_at") for r in reports]
    protocol["merged_from"] = args.reports
    build_summary = None
    if args.build_summary:
        build_data = json.loads(Path(args.build_summary).read_text(encoding="utf-8"))
        build_summary = build_data
        protocol["construction_tasks"] = build_data.get("protocol", {}).get(
            "construction_tasks", build_data.get("construction", [])
        )
    merged = {
        "protocol": protocol,
        "construction": build_summary.get("construction", []) if build_summary else [],
        "consolidation": build_summary.get("consolidation") if build_summary else None,
        "pairs": pairs,
        "summary": summary,
        "snapshots": {"snapshot_dir": build_summary.get("snapshot_dir")} if build_summary else {},
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"merged {len(pairs)} pairs -> {out}")
    for name, row in summary["comparisons"].items():
        print(
            f"{name:<36} gain={row['success_gain']:+.3f} W/L/T={row['wins']}/{row['losses']}/{row['ties']} "
            f"neg={row['negative_transfer_rate']:.3f} dTok={row['avg_delta_tokens']:+.0f} "
            f"dRepeat={row['avg_delta_repeated_calls']:+.2f}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

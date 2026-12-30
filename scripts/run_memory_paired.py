"""三臂记忆配对实验：No Memory / Raw Episodic / Evidence-Guided Memory。

构建集按序执行一次（Raw Episodic 写入候选记忆 + 快照）；Evidence-Guided 臂
在同一快照副本上做证据巩固（verified Semantic 记忆）。留出集逐题、逐重复
运行三臂并从同一构建快照恢复，统计逐任务胜负、负迁移率、额外 Token 与重复操作。

用法：
    python scripts/run_memory_paired.py -c configs/memory.yaml
    python scripts/run_memory_paired.py -c configs/memory.yaml --repeat 2 --arms no_memory,raw_episodic,evidence_guided
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from vare.config import Config
from vare.memory.consolidation import consolidate
from vare.memory.controller import MemoryController
from vare.memory.store import EvidenceStore, MemoryStore
from vare.runner.harness import run_task
from vare.runner.task import Task
from vare.trace import read_trajectory

ARMS = ("no_memory", "raw_episodic", "evidence_guided", "family_gated")
GATE_FAMILIES = ("state-machine", "contract")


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
        "cost_usd": outcome.cost_usd,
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


def _tool_stats(log_dir: Path) -> dict:
    """统计重复操作：相同工具名与相同参数的重复调用次数。"""
    traj = log_dir / "trajectory.jsonl"
    if not traj.exists():
        return {"tool_tokens": 0, "repeated_calls": 0, "invalid_calls": 0}
    seen: dict[str, int] = {}
    repeated = 0
    invalid = 0
    total = 0
    for event in read_trajectory(traj):
        if event.get("type") != "tool":
            continue
        total += 1
        key = json.dumps(
            [event.get("name"), event.get("arguments") or {}],
            ensure_ascii=False,
            sort_keys=True,
            default=str,
        )
        if key in seen:
            repeated += 1
        seen[key] = seen.get(key, 0) + 1
        if not event.get("ok", True):
            invalid += 1
    return {"tool_calls_seen": total, "repeated_calls": repeated, "failed_tool_calls": invalid}


def _split_tasks(benchmark: Path) -> dict[str, list[str]]:
    manifest = json.loads((benchmark / "manifest.json").read_text(encoding="utf-8"))
    splits: dict[str, list[str]] = {}
    for entry in manifest["tasks"]:
        splits.setdefault(entry.get("split", "construction"), []).append(entry["id"])
    return splits


def _run_arm(cfg, task, arm: str, snapshot: Path | None, runs_dir: Path, evidence_dir: Path, args, rep: int):
    family = task.tags[0] if task.tags else ""
    gated = arm != "family_gated" or family in set(args.gate_families.split(","))
    db_path = runs_dir / f"{task.id}-r{rep}-{arm}.db"
    attempts = 0
    while True:
        attempts += 1
        if db_path.exists():
            db_path.unlink()
        if arm == "no_memory" or not gated:
            store = MemoryStore(db_path)
            ctrl = RecordingController(store, enabled=False)
        else:
            if snapshot is None:
                raise FileNotFoundError("缺少构建集记忆快照")
            store = MemoryStore.restore(snapshot.parent, db_path)
            ctrl = RecordingController(
                store,
                evidence=EvidenceStore(evidence_dir),
                top_k=args.memory_top_k,
                max_age_s=args.max_age_s,
                evidence_guided=arm in ("evidence_guided", "family_gated"),
            )
        try:
            outcome = run_task(cfg, task, memory=ctrl)
            meta = _memory_meta(ctrl)
            tool_stats = _tool_stats(cfg.resolve(cfg.runner.logs_dir) / outcome.run_id)
        finally:
            store.close()
        if outcome.stop_reason == "model_error" and attempts <= args.model_error_retries:
            print(f"[paired] retry {task.id} r{rep} {arm} attempt={attempts} model_error", flush=True)
            continue
        break
    row = {**_outcome_dict(outcome), **meta, **tool_stats, "attempts": attempts}
    if arm == "family_gated":
        row["gated_inject"] = gated
    return row


def _aggregate(arm_rows: list[dict]) -> dict:
    n = len(arm_rows)
    if not n:
        return {}
    total_calls = sum(r.get("tool_calls", 0) for r in arm_rows)
    return {
        "n": n,
        "success_rate": sum(1 for r in arm_rows if r["success"]) / n,
        "avg_tokens": sum(r["total_tokens"] for r in arm_rows) / n,
        "avg_cost_usd": sum(r.get("cost_usd", 0.0) for r in arm_rows) / n,
        "avg_wall_clock_s": sum(r["wall_clock_s"] for r in arm_rows) / n,
        "avg_steps": sum(r["steps"] for r in arm_rows) / n,
        "memory_hit_rate": sum(1 for r in arm_rows if r.get("hit")) / n,
        "avg_injected_tokens": sum(r.get("injected_tokens", 0) for r in arm_rows) / n,
        "avg_repeated_calls": sum(r.get("repeated_calls", 0) for r in arm_rows) / n,
        "repeated_call_rate": (
            sum(r.get("repeated_calls", 0) for r in arm_rows) / total_calls if total_calls else 0.0
        ),
    }


def _compare(pairs: list[dict], arm: str, baseline: str = "no_memory") -> dict:
    n = len(pairs)
    if not n:
        return {}
    arm_rows = [p[arm] for p in pairs]
    base_rows = [p[baseline] for p in pairs]
    arm_rate = sum(r["success"] for r in arm_rows) / n
    base_rate = sum(r["success"] for r in base_rows) / n
    deltas_tokens = [a["total_tokens"] - b["total_tokens"] for a, b in zip(arm_rows, base_rows)]
    deltas_cost = [a.get("cost_usd", 0.0) - b.get("cost_usd", 0.0) for a, b in zip(arm_rows, base_rows)]
    deltas_wall = [a["wall_clock_s"] - b["wall_clock_s"] for a, b in zip(arm_rows, base_rows)]
    deltas_repeat = [a.get("repeated_calls", 0) - b.get("repeated_calls", 0) for a, b in zip(arm_rows, base_rows)]
    wins = sum(1 for a, b in zip(arm_rows, base_rows) if a["success"] and not b["success"])
    losses = sum(1 for a, b in zip(arm_rows, base_rows) if b["success"] and not a["success"])
    win_tokens = [d for d, a, b in zip(deltas_tokens, arm_rows, base_rows) if a["success"] and not b["success"]]
    loss_tokens = [d for d, a, b in zip(deltas_tokens, arm_rows, base_rows) if b["success"] and not a["success"]]
    gain = arm_rate - base_rate
    avg_delta_cost = sum(deltas_cost) / n
    arm_success = [r for r in arm_rows if r["success"]]
    base_success = [r for r in base_rows if r["success"]]
    return {
        "n_pairs": n,
        "success_rate_arm": arm_rate,
        "success_rate_baseline": base_rate,
        "success_gain": round(gain, 4),
        "wins": wins,
        "losses": losses,
        "ties": n - wins - losses,
        "negative_transfer_rate": round(losses / n, 4),
        "memory_induced_regression": losses,
        "avg_delta_tokens": sum(deltas_tokens) / n,
        "total_tokens_arm": sum(r["total_tokens"] for r in arm_rows),
        "total_tokens_baseline": sum(r["total_tokens"] for r in base_rows),
        "avg_delta_tokens_on_wins": (sum(win_tokens) / len(win_tokens)) if win_tokens else 0.0,
        "avg_delta_tokens_on_losses": (sum(loss_tokens) / len(loss_tokens)) if loss_tokens else 0.0,
        "avg_tokens_per_success_arm": (
            sum(r["total_tokens"] for r in arm_success) / len(arm_success) if arm_success else None
        ),
        "avg_tokens_per_success_baseline": (
            sum(r["total_tokens"] for r in base_success) / len(base_success) if base_success else None
        ),
        "avg_delta_cost_usd": avg_delta_cost,
        "avg_delta_wall_clock_s": round(sum(deltas_wall) / n, 3),
        "avg_delta_repeated_calls": sum(deltas_repeat) / n,
        "net_utility_success": round(gain, 4),
        "net_utility_task_value1_minus_cost": round(gain - avg_delta_cost, 6),
        "break_even_usd_per_1m_tokens": (
            round(gain * 1e6 / sum(deltas_tokens), 4) if sum(deltas_tokens) != 0 else None
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="三臂记忆配对实验")
    parser.add_argument("-c", "--config", default="configs/memory.yaml")
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument("--memory-top-k", type=int, default=3)
    parser.add_argument("--max-age-s", type=float, default=None)
    parser.add_argument("--arms", default=",".join(ARMS))
    parser.add_argument("--construction-limit", type=int, default=0, help="只跑前 N 道构建题（调试用）")
    parser.add_argument("--build-only", action="store_true", help="只跑构建集并保存记忆快照")
    parser.add_argument("--snapshot-source", default=None, help="复用已有构建快照目录（跳过构建阶段）")
    parser.add_argument("--holdout-tasks", default=None, help="逗号分隔留出题子集（分片并行用）")
    parser.add_argument("--tag", default="", help="实验目录后缀")
    parser.add_argument("--model-error-retries", type=int, default=2, help="单臂运行 model_error 时重跑次数")
    parser.add_argument("--resume-dir", default=None, help="复用已有实验目录，跳过 pairs.jsonl 中已完成的配对")
    parser.add_argument(
        "--gate-families",
        default=",".join(GATE_FAMILIES),
        help="family_gated 臂允许注入的任务族（逗号分隔），其余族按 no_memory 运行",
    )
    args = parser.parse_args()
    arms = [a.strip() for a in args.arms.split(",") if a.strip()]
    unknown = [a for a in arms if a not in ARMS]
    if unknown:
        print(f"[paired] 未知臂: {unknown}", file=sys.stderr)
        return 2

    cfg = Config.load(args.config)
    benchmark = cfg.resolve(cfg.runner.benchmark_dir)
    splits = _split_tasks(benchmark)
    build_ids = splits.get("construction", [])
    holdout_ids = splits.get("holdout", [])
    if args.holdout_tasks:
        selected = [t.strip() for t in args.holdout_tasks.split(",") if t.strip()]
        missing = [t for t in selected if t not in holdout_ids]
        if missing:
            print(f"[paired] 非留出题: {missing}", file=sys.stderr)
            return 2
        holdout_ids = selected
    if args.construction_limit > 0:
        build_ids = build_ids[: args.construction_limit]
    if not holdout_ids:
        print("[paired] manifest 缺少 holdout 任务", file=sys.stderr)
        return 2

    stamp = time.strftime("%Y%m%d-%H%M%S")
    suffix = f"-{args.tag}" if args.tag else ""
    if args.resume_dir:
        exp_dir = cfg.resolve(args.resume_dir)
    else:
        exp_dir = cfg.resolve(cfg.runner.experiments_dir) / f"{stamp}-memory-paired{suffix}"
    exp_dir.mkdir(parents=True, exist_ok=True)
    evidence_dir = exp_dir / "evidence"
    build_db = exp_dir / "construction.db"
    runs_dir = exp_dir / "runs"
    runs_dir.mkdir(exist_ok=True)

    print(f"[paired] config={cfg.model.name} arms={arms} build={len(build_ids)} holdout={len(holdout_ids)}", flush=True)
    print(f"[paired] experiments={exp_dir}", flush=True)

    construction = []
    consolidation = None
    snapshot_source = None
    if args.snapshot_source:
        source = cfg.resolve(args.snapshot_source)
        raw_snapshot = source / "raw_snapshot" / "memory.db"
        guided_snapshot = source / "guided_snapshot" / "memory.db"
        if not raw_snapshot.exists():
            print(f"[paired] 缺少快照: {raw_snapshot}", file=sys.stderr)
            return 2
        if ("evidence_guided" in arms or "family_gated" in arms) and not guided_snapshot.exists():
            print(f"[paired] 缺少快照: {guided_snapshot}", file=sys.stderr)
            return 2
        snapshot_source = str(source)
        meta_path = source / "consolidation.json"
        if meta_path.exists():
            consolidation = json.loads(meta_path.read_text(encoding="utf-8"))
        print(f"[paired] reuse snapshots={source}", flush=True)
    else:
        if not build_ids:
            print("[paired] manifest 缺少 construction 任务", file=sys.stderr)
            return 2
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
                row.update(_tool_stats(cfg.resolve(cfg.runner.logs_dir) / outcome.run_id))
                construction.append(row)
                print(
                    f"build  {task_id:<28} ok={int(outcome.success)} pub={int(outcome.public_ok)} "
                    f"hid={int(outcome.hidden_ok)} steps={outcome.steps} tok={outcome.total_tokens}",
                    flush=True,
                )
            raw_snapshot = ctrl.snapshot(exp_dir / "raw_snapshot")

        guided_snapshot = None
        if "evidence_guided" in arms or "family_gated" in arms:
            # 在 Raw 快照副本上巩固，保留原始候选记录作审计；Evidence-Guided 臂只检索 verified。
            guided_store = MemoryStore.restore(raw_snapshot.parent, exp_dir / "guided.db")
            try:
                consolidation = consolidate(guided_store)
                guided_snapshot = guided_store.snapshot(exp_dir / "guided_snapshot")
            finally:
                guided_store.close()
            print(
                f"[paired] consolidated={consolidation['promoted']} "
                f"eligible={consolidation['eligible_episodes']} skipped={consolidation['skipped']}",
                flush=True,
            )
        if args.build_only:
            (exp_dir / "build_summary.json").write_text(
                json.dumps(
                    {
                        "construction": construction,
                        "consolidation": consolidation,
                        "raw_snapshot": str(raw_snapshot),
                        "guided_snapshot": str(guided_snapshot) if guided_snapshot else None,
                        "snapshot_dir": str(raw_snapshot.parent),
                        "protocol": {
                            "model": cfg.model.name,
                            "temperature": cfg.model.temperature,
                            "max_steps": cfg.agent.max_steps,
                            "token_budget": cfg.agent.token_budget,
                            "memory_top_k": args.memory_top_k,
                            "construction_tasks": build_ids,
                        },
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )
            if consolidation is not None:
                (exp_dir / "consolidation.json").write_text(
                    json.dumps(consolidation, ensure_ascii=False, indent=2), encoding="utf-8"
                )
            print(f"[paired] build-only snapshots={raw_snapshot.parent}")
            return 0

    snapshots = {
        "raw_episodic": raw_snapshot,
        "evidence_guided": guided_snapshot,
        "family_gated": guided_snapshot,
    }

    pairs: list[dict] = []
    pairs_path = exp_dir / "pairs.jsonl"
    if args.resume_dir and pairs_path.exists():
        for line in pairs_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                pairs.append(json.loads(line))
    done = {(p["task_id"], p["repeat"]) for p in pairs}
    if pairs:
        print(f"[paired] resume pairs={len(pairs)} from {pairs_path}", flush=True)
    for task_id in holdout_ids:
        task = Task.load(benchmark / "tasks" / task_id)
        for rep in range(1, max(1, args.repeat) + 1):
            if (task_id, rep) in done:
                print(f"[paired] skip {task_id} r{rep} (done)", flush=True)
                continue
            # 臂顺序按题轮换，降低 API 时序对固定臂的偏置
            order = arms[rep % len(arms):] + arms[: rep % len(arms)]
            row = {"task_id": task_id, "repeat": rep, "arm_order": order}
            for arm in order:
                row[arm] = _run_arm(cfg, task, arm, snapshots.get(arm), runs_dir, evidence_dir, args, rep)
            pairs.append(row)
            with pairs_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                fh.flush()
            base = row.get("no_memory", {})
            line = f"holdout {task_id:<28} r{rep}"
            for arm in arms:
                if arm in row:
                    line += f" {arm}={int(row[arm]['success'])}/{row[arm]['total_tokens']}"
            print(line + f" nomem_base={int(base.get('success', 0))}", flush=True)

    summary = {"arms": {}, "comparisons": {}}
    for arm in arms:
        summary["arms"][arm] = _aggregate([p[arm] for p in pairs if arm in p])
    if "no_memory" in arms:
        for arm in arms:
            if arm != "no_memory":
                summary["comparisons"][f"{arm}_vs_no_memory"] = _compare(pairs, arm, "no_memory")
    if "raw_episodic" in arms and "evidence_guided" in arms:
        summary["comparisons"]["evidence_guided_vs_raw_episodic"] = _compare(
            pairs, "evidence_guided", "raw_episodic"
        )

    report = {
        "protocol": {
            "model": cfg.model.name,
            "temperature": cfg.model.temperature,
            "max_steps": cfg.agent.max_steps,
            "token_budget": cfg.agent.token_budget,
            "wall_clock_budget_s": cfg.agent.wall_clock_s,
            "task_value": 1.0,
            "prompt_usd_per_1m": cfg.model.prompt_usd_per_1m,
            "completion_usd_per_1m": cfg.model.completion_usd_per_1m,
            "memory_top_k": args.memory_top_k,
            "memory_max_age_s": args.max_age_s,
            "repeat": args.repeat,
            "model_error_retries": args.model_error_retries,
            "gate_families": args.gate_families.split(","),
            "construction_tasks": build_ids,
            "holdout_tasks": holdout_ids,
            "arms": {
                "no_memory": "空库 + MemoryController(enabled=False)，不读不写",
                "raw_episodic": "构建集原始 Episodic candidate 快照（成功与失败经历均保留）",
                "evidence_guided": "Raw 快照经 consolidate 生成 verified Semantic 记忆；只注入 verified 且带证据的适用记忆",
                "family_gated": f"同 evidence_guided，但仅 {','.join(args.gate_families.split(','))} 族注入；其余族等价 no_memory（不读不写）",
            },
            "pairing": "每道留出题同一 repeat 内运行各臂；臂顺序按 repeat 轮换；同模型/预算/温度",
            "snapshot_source": snapshot_source,
            "started_at": stamp,
            "finished_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        },
        "construction": construction,
        "consolidation": consolidation,
        "pairs": pairs,
        "summary": summary,
        "snapshots": {k: str(v) for k, v in snapshots.items() if v},
    }
    out_path = exp_dir / "report.json"
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\n三臂汇总")
    for arm, row in summary["arms"].items():
        print(f"{arm:<18} ok={row['success_rate']:.3f} tok={row['avg_tokens']:.0f} hit={row['memory_hit_rate']:.2f}")
    for name, row in summary["comparisons"].items():
        print(
            f"{name:<36} gain={row['success_gain']:+.3f} W/L/T={row['wins']}/{row['losses']}/{row['ties']} "
            f"neg_transfer={row['negative_transfer_rate']:.3f} dTok={row['avg_delta_tokens']:+.0f} "
            f"dRepeat={row['avg_delta_repeated_calls']:+.2f}"
        )
    print(f"\n报告 {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""四组策略对照矩阵：L1 冒烟 + L2–L4 × 策略 × 重复。

默认只打印估算（运行次数 / 时长 / Token），加 --execute 才真正调模型。
繁重实验放 Vanda/Atlas：集群节点上 `python scripts/run_matrix.py --execute` 即可，
结果按策略落到 experiments/<stamp>-matrix/<strategy>/report.json 与 summary.json。
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from vare.config import STRATEGIES, Config, ConfigError  # noqa: E402
from vare.evaluation.metrics import write_report  # noqa: E402
from vare.runner.harness import run_suite  # noqa: E402
from vare.runner.task import TaskError, load_manifest  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="VARE 四策略对照矩阵")
    p.add_argument("-c", "--config", default=None)
    p.add_argument("--suite", default=None, help="套件名，默认读配置")
    p.add_argument("--strategies", default=",".join(STRATEGIES))
    p.add_argument("--levels", default="L2,L3,L4", help="主实验分级")
    p.add_argument("--tasks", default=None, help="逗号分隔的任务子集，给出时忽略 --levels")
    p.add_argument("--smoke-count", type=int, default=5, help="L1 冒烟题数量（只跑 direct）")
    p.add_argument("--repeat", type=int, default=3)
    p.add_argument("--rounds", type=int, default=3, help="多轮策略最大轮数")
    p.add_argument("--per-run-s", type=float, default=40.0, help="实测单轮均值秒数（w3 全量约 27–49s）")
    p.add_argument("--multi-round-factor", type=float, default=2.2, help="多轮策略的轮数与验证开销系数")
    p.add_argument("--tokens-per-run", type=int, default=20000)
    p.add_argument("--max-hours", type=float, default=None, help="估算超限即中止，需 --force 放行")
    p.add_argument("--force", action="store_true")
    p.add_argument("--execute", action="store_true", help="真正跑，不加则只估算")
    p.add_argument("--keep", action="store_true")
    return p


def parse_strategies(raw: str) -> list[str]:
    picked = [s.strip() for s in raw.split(",") if s.strip()]
    bad = [s for s in picked if s not in STRATEGIES]
    if bad or not picked:
        raise SystemExit(f"[matrix] 非法策略: {', '.join(bad) or '(空)'}，可选 {', '.join(STRATEGIES)}")
    return picked


def plan(cfg: Config, levels: set[str], smoke_count: int, strategies: list[str], repeat: int, tasks=None):
    entries = load_manifest(cfg.resolve(cfg.runner.benchmark_dir))
    if not entries:
        raise TaskError("缺少 manifest.json")
    smoke_ids = [e["id"] for e in entries if e.get("smoke")][: max(0, smoke_count)]
    if tasks:
        known = {e["id"] for e in entries}
        unknown = [t for t in tasks if t not in known]
        if unknown:
            raise TaskError(f"未知任务: {', '.join(unknown)}")
        level_ids = list(tasks)
    else:
        level_ids = [e["id"] for e in entries if e.get("level") in levels]
    runs = len(smoke_ids) + len(level_ids) * len(strategies) * repeat
    return smoke_ids, level_ids, runs


def estimate(smoke_count, level_count, strategies, repeat, per_run_s, factor, tokens_per_run):
    seconds = smoke_count * per_run_s * 0.6
    tokens = smoke_count * tokens_per_run * 0.4
    for strategy in strategies:
        k = 1.0 if strategy == "direct" else factor
        level_runs = level_count * repeat
        seconds += level_runs * per_run_s * k
        tokens += level_runs * tokens_per_run * k
    return seconds, int(tokens)


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        cfg = Config.load(args.config)
    except ConfigError as exc:
        print(f"[matrix] {exc}", file=sys.stderr)
        return 2
    strategies = parse_strategies(args.strategies)
    levels = {x.strip().upper() for x in args.levels.split(",") if x.strip()}
    benchmark = cfg.resolve(cfg.runner.benchmark_dir)
    suite = args.suite
    if not suite:
        manifest = json.loads((benchmark / "manifest.json").read_text(encoding="utf-8"))
        suite = str(manifest.get("suite") or benchmark.name)
    smoke_ids, level_ids, runs = plan(
        cfg, levels, args.smoke_count, strategies, args.repeat,
        [t.strip() for t in args.tasks.split(",") if t.strip()] if args.tasks else None,
    )
    seconds, tokens = estimate(
        len(smoke_ids),
        len(level_ids),
        strategies,
        args.repeat,
        args.per_run_s,
        args.multi_round_factor,
        args.tokens_per_run,
    )
    hours = seconds / 3600

    print(f"模型          {cfg.model.name}  ({cfg.model.base_url})")
    print(f"任务          L1 冒烟 {len(smoke_ids)} 题 + {len(level_ids)} 题（{','.join(level_ids)}）" if args.tasks
          else f"任务          L1 冒烟 {len(smoke_ids)} 题 + {','.join(sorted(levels))} {len(level_ids)} 题")
    print(f"策略          {', '.join(strategies)}；重复 {args.repeat}；轮数上限 {args.rounds}")
    print(f"运行次数      {runs}")
    print(f"预计时长      {hours:.1f} 小时（{seconds / 60:.0f} 分钟）")
    print(f"预计 Token    {tokens / 1e6:.1f}M")

    if args.max_hours is not None and hours > args.max_hours and not args.force:
        print(f"[matrix] 估算 {hours:.1f}h 超过上限 {args.max_hours}h，中止（--force 可放行）", file=sys.stderr)
        return 2
    if not args.execute:
        print("\n仅估算。集群提交后加 --execute 运行。")
        return 0

    stamp = time.strftime("%Y%m%d-%H%M%S")
    out_dir = cfg.resolve(cfg.runner.experiments_dir) / f"{stamp}-matrix"
    out_dir.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    summary = {"suite": suite, "repeat": args.repeat, "rounds": args.rounds, "strategies": {}}

    if smoke_ids:
        report = run_suite(
            cfg, suite=suite, task_ids=smoke_ids, strategy="direct",
            repeat=1, max_rounds=args.rounds, keep=args.keep,
            on_result=lambda o: print(f"smoke {o.task_id} {'Y' if o.success else 'N'} {o.wall_clock_s:.1f}s", flush=True),
        )
        write_report(report, out_dir / "smoke" / "report.json")
        summary["strategies"]["smoke"] = report.metrics

    for strategy in strategies:
        report = run_suite(
            cfg, suite=suite, task_ids=level_ids, strategy=strategy,
            repeat=args.repeat, max_rounds=args.rounds, keep=args.keep,
            on_result=lambda o: print(
                f"{o.strategy:<9} {o.task_id} {'Y' if o.success else 'N'} {o.rounds}r "
                f"{o.wall_clock_s:.1f}s {o.total_tokens}tok",
                flush=True,
            ),
        )
        write_report(report, out_dir / strategy / "report.json")
        summary["strategies"][strategy] = report.metrics
        print(f"[{strategy}] {report.metrics.get('success_rate')} 完成，报告 {out_dir / strategy}", flush=True)

    summary["wall_clock_h"] = round((time.monotonic() - started) / 3600, 2)
    summary["estimated_h"] = round(hours, 2)
    summary["runs"] = runs
    summary["estimated_tokens"] = tokens
    (out_dir / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"\n汇总 {out_dir / 'summary.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""命令行入口：python -m vare <command>。"""

from __future__ import annotations

import argparse
import json
import sys
import time

from vare.agent.loop import AgentLoop, load_mock_script
from vare.agent.model import ModelClient
from vare.agent.tools import Workspace
from vare.config import STRATEGIES, Config, ConfigError
from vare.data.dataset import load_samples, write_dataset
from vare.evaluation.metrics import TaskOutcome, write_report
from vare.runner.harness import run_suite, run_task
from vare.runner.task import Task, TaskError
from vare.train.sft import TrainConfig, run as run_sft

EXIT_OK = 0
EXIT_ERROR = 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="vare", description="VARE coding agent harness")
    parser.add_argument(
        "-c",
        "--config",
        default=None,
        help="配置文件路径，默认取环境变量 VARE_CONFIG 或 configs/default.yaml",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    doctor = sub.add_parser("doctor", help="检查配置与运行环境")
    doctor.add_argument("--json", action="store_true", help="以 JSON 输出")

    run = sub.add_parser("run", help="在隔离工作区运行单个任务")
    run.add_argument("--task", default=None, help="benchmark 任务 ID，例如 task_001")
    run.add_argument("--goal", default=None, help="自由任务目标（不用 benchmark 时）")
    run.add_argument("--path", default=".", help="工作区路径，配合 --goal 使用")
    run.add_argument("--mock", default=None, help="JSON 脚本路径，用 MockModel 离线运行")
    run.add_argument("--keep", action="store_true", help="保留隔离工作区用于排查")
    run.add_argument(
        "--strategy",
        default=None,
        choices=STRATEGIES,
        help="执行策略，默认取配置 runner.strategy",
    )
    run.add_argument("--rounds", type=int, default=None, help="多轮策略的最大轮数")

    evaluate = sub.add_parser("evaluate", help="运行任务集并汇总指标")
    evaluate.add_argument("--suite", default="w1", help="任务集名称，默认 w1")
    evaluate.add_argument("--tasks", default=None, help="逗号分隔的任务 ID 子集")
    evaluate.add_argument(
        "--levels",
        default="L2,L3,L4",
        help="按分级过滤，逗号分隔；all 表示全部（默认 L2,L3,L4，跳过已全过的 L1）",
    )
    evaluate.add_argument("--smoke", action="store_true", help="只跑 manifest 中标记 smoke 的冒烟题")
    evaluate.add_argument("--keep", action="store_true", help="保留隔离工作区用于排查")
    evaluate.add_argument(
        "--strategy",
        default=None,
        choices=STRATEGIES,
        help="direct/retry/verifier/recovery，默认取配置",
    )
    evaluate.add_argument("--repeat", type=int, default=None, help="每个任务重复次数，报告给中位数与波动")
    evaluate.add_argument("--rounds", type=int, default=None, help="多轮策略的最大轮数")

    data = sub.add_parser("data", help="从 logs/experiments 构建轨迹数据集")
    data.add_argument("--logs", default=None, help="轨迹目录，默认取 runner.logs_dir")
    data.add_argument("--experiments", default=None, help="实验报告目录，默认取 runner.experiments_dir")
    data.add_argument("--out", default="data", help="输出目录，默认 data/")
    data.add_argument("--seed", type=int, default=0, help="任务划分种子")

    train = sub.add_parser("train", help="LoRA SFT 微调（需 GPU；--dry-run 只校验数据）")
    train.add_argument("--data", default="data/train.jsonl", help="训练集 JSONL")
    train.add_argument("--out", default="adapters/qwen25-coder-1.5b-sft", help="adapter 输出目录")
    train.add_argument("--model", default=None, help="基座模型，默认 Qwen2.5-Coder-1.5B-Instruct")
    train.add_argument("--quality", default="success", help="逗号分隔的质量过滤，all 表示全收")
    train.add_argument("--max-len", type=int, default=8192, help="单样本最大 Token")
    train.add_argument("--epochs", type=float, default=3.0)
    train.add_argument("--lr", type=float, default=1e-4)
    train.add_argument("--batch-size", type=int, default=2)
    train.add_argument("--grad-accum", type=int, default=8)
    train.add_argument("--limit", type=int, default=0, help="只取前 N 条（冒烟用）")
    train.add_argument("--dry-run", action="store_true", help="只打印数据统计，不加载 torch")
    return parser


def cmd_doctor(cfg: Config, as_json: bool) -> int:
    info = cfg.summary()
    if as_json:
        print(json.dumps(info, ensure_ascii=False, indent=2))
        return EXIT_OK
    print(f"config        {info['config']}")
    print(f"model         {info['model']}  ({info['base_url']})")
    print(f"api key       {info['api_key_env']} = {'已设置' if info['api_key_present'] else '未设置'}")
    print(f"max steps     {info['max_steps']}")
    print(f"token budget  {info['token_budget']}")
    print(f"cost budget   ${info['cost_budget_usd']}")
    print(f"wall clock    {info['wall_clock_s']}s")
    for name, path in info["paths"].items():
        print(f"{name:<13} {path}")
    return EXIT_OK


def _build_model(cfg: Config, mock_path: str | None):
    if mock_path:
        return load_mock_script(mock_path)
    return ModelClient(cfg)


def _print_outcome(outcome: TaskOutcome) -> None:
    print(f"task          {outcome.task_id}")
    print(f"run_id        {outcome.run_id}")
    print(f"strategy      {outcome.strategy}（{outcome.rounds} 轮{'，已回滚' if outcome.rolled_back else ''}）")
    print(f"success       {'是' if outcome.success else '否'}")
    print(f"public/hidden {outcome.public_ok} / {outcome.hidden_ok}")
    print(f"stop_reason   {outcome.stop_reason}")
    print(f"steps         {outcome.steps}")
    print(f"tool calls    {outcome.tool_calls}（无效 {outcome.invalid_tool_calls}）")
    print(f"tokens        {outcome.total_tokens}")
    print(f"cost          ${outcome.cost_usd:.6f}")
    print(f"wall clock    {outcome.wall_clock_s}s")
    if outcome.changed_files:
        print(f"changed       {', '.join(outcome.changed_files)}")
    if outcome.error:
        print(f"error         {outcome.error}")


def cmd_run(cfg: Config, args: argparse.Namespace) -> int:
    if args.task:
        try:
            task = Task.from_benchmark(cfg.resolve(cfg.runner.benchmark_dir), args.task)
        except TaskError as exc:
            print(f"[run] {exc}", file=sys.stderr)
            return EXIT_ERROR
        try:
            model = _build_model(cfg, args.mock)
        except (OSError, ValueError, ConfigError) as exc:
            print(f"[run] 模型初始化失败: {exc}", file=sys.stderr)
            return EXIT_ERROR
        outcome = run_task(
            cfg,
            task,
            model=model,
            keep=args.keep,
            strategy=args.strategy or cfg.runner.strategy,
            max_rounds=args.rounds or cfg.runner.max_rounds,
        )
        _print_outcome(outcome)
        return EXIT_OK if outcome.success else EXIT_ERROR

    if not args.goal:
        print("[run] 缺少 --task 或 --goal", file=sys.stderr)
        return EXIT_ERROR
    root = cfg.resolve(args.path)
    if not root.is_dir():
        print(f"[run] 工作区不存在: {root}", file=sys.stderr)
        return EXIT_ERROR
    try:
        model = _build_model(cfg, args.mock)
    except (OSError, ValueError, ConfigError) as exc:
        print(f"[run] 模型初始化失败: {exc}", file=sys.stderr)
        return EXIT_ERROR

    workspace = Workspace.from_config(cfg, root)
    result = AgentLoop(cfg, model, workspace).run(args.goal)
    print(f"run_id        {result.run_id}")
    print(f"stop_reason   {result.stop_reason}")
    print(f"steps         {result.steps}")
    print(f"tool calls    {result.tool_calls}（无效 {result.invalid_tool_calls}）")
    print(f"tokens        {result.usage.total_tokens}")
    print(f"cost          ${result.cost_usd:.6f}")
    print(f"wall clock    {result.wall_clock_s}s")
    if result.error:
        print(f"error         {result.error}")
    print(f"final         {result.final_content}")
    return EXIT_OK if result.completed else EXIT_ERROR


def _print_row(o: TaskOutcome) -> None:
    print(
        f"{o.task_id:<10} {'Y' if o.success else 'N':<4} {'Y' if o.public_ok else 'N':<4} "
        f"{'Y' if o.hidden_ok else 'N':<4} {o.steps:>5} "
        f"{o.tool_calls:>3}({o.invalid_tool_calls}) {o.total_tokens:>8} {o.cost_usd:>9.6f}  "
        f"{o.wall_clock_s:>7.1f}s  {o.rounds}r{'+rollback' if o.rolled_back else ''}  {o.stop_reason}",
        flush=True,
    )


def cmd_evaluate(cfg: Config, args: argparse.Namespace) -> int:
    task_ids = [t.strip() for t in args.tasks.split(",") if t.strip()] if args.tasks else None
    levels: set[str] | None = None
    strategy = args.strategy or cfg.runner.strategy
    repeat = max(1, args.repeat or cfg.runner.repeat)
    max_rounds = max(1, args.rounds or cfg.runner.max_rounds)
    suffix = f"-{strategy}" + (f"-x{repeat}" if repeat > 1 else "")
    if not task_ids:
        raw = (args.levels or "").strip()
        levels = None if raw.lower() == "all" else {x.strip().upper() for x in raw.split(",") if x.strip()}
        bad = sorted(levels - {"L1", "L2", "L3", "L4"}) if levels else []
        if bad:
            print(f"[evaluate] 非法分级: {', '.join(bad)}（可选 L1/L2/L3/L4/all）", file=sys.stderr)
            return EXIT_ERROR
        if args.smoke:
            levels = None
        suffix += "-smoke" if args.smoke else ("-" + "+".join(sorted(levels)) if levels else "")
        print(
            f"filter        levels={','.join(sorted(levels)) if levels else 'all'} smoke={args.smoke}",
            flush=True,
        )
    print(f"strategy      {strategy}  轮数上限={max_rounds}  重复={repeat}", flush=True)
    print(
        f"{'task':<10} {'ok':<4} {'pub':<4} {'hid':<4} {'steps':>5} {'tools':>6} "
        f"{'tokens':>8} {'cost$':>9}  {'wall':>8}  round  stop",
        flush=True,
    )
    try:
        report = run_suite(
            cfg,
            suite=args.suite,
            task_ids=task_ids,
            keep=args.keep,
            on_result=_print_row,
            levels=levels,
            smoke=args.smoke,
            strategy=strategy,
            repeat=repeat,
            max_rounds=max_rounds,
        )
    except (TaskError, ConfigError) as exc:
        print(f"[evaluate] {exc}", file=sys.stderr)
        return EXIT_ERROR

    print("\n指标")
    for key, value in report.metrics.items():
        print(f"{key:<28} {value}")
    if repeat > 1:
        print("\n每任务中位数")
        print(f"{'task':<10} {'runs':>4} {'ok':>3} {'rate':>6} {'wall_med':>9} {'wall_std':>8} {'tok_med':>9} {'rounds':>6}")
        for item in report.per_task:
            print(
                f"{item.task_id:<10} {item.runs:>4} {item.success_count:>3} {item.success_rate:>6.2f} "
                f"{item.wall_clock_median_s:>8.1f}s {item.wall_clock_std_s:>7.1f}s "
                f"{item.tokens_median:>9.0f} {item.rounds_median:>6.1f}"
            )

    stamp = time.strftime("%Y%m%d-%H%M%S")
    path = cfg.resolve(cfg.runner.experiments_dir) / f"{stamp}-{args.suite}{suffix}" / "report.json"
    write_report(report, path)
    print(f"\n报告 {path}")
    return EXIT_OK


def cmd_data(cfg: Config, args: argparse.Namespace) -> int:
    logs = cfg.resolve(args.logs or cfg.runner.logs_dir)
    if not logs.is_dir():
        print(f"[data] 轨迹目录不存在: {logs}", file=sys.stderr)
        return EXIT_ERROR
    experiments = cfg.resolve(args.experiments or cfg.runner.experiments_dir)
    samples, stats = load_samples(
        logs, experiments if experiments.is_dir() else None, seed=args.seed
    )
    out_dir = cfg.resolve(args.out)
    write_dataset(samples, stats, out_dir)
    print(f"scanned       {stats['runs_scanned']} runs")
    print(f"samples       {stats['samples']}  丢弃 {stats['dropped'] or '无'}")
    print(f"quality       {stats['quality'] or '无'}")
    for split in ("train", "val", "test"):
        print(
            f"{split:<13} {stats['split_samples'].get(split, 0):>4} 样本 / "
            f"{len(stats['split_tasks'][split])} 任务"
        )
    print(f"output        {out_dir}")
    return EXIT_OK


def cmd_train(cfg: Config, args: argparse.Namespace) -> int:
    quality = (
        ()
        if args.quality.strip().lower() == "all"
        else tuple(x.strip() for x in args.quality.split(",") if x.strip())
    )
    tc = TrainConfig(
        data=str(cfg.resolve(args.data)),
        out=str(cfg.resolve(args.out)),
        quality=quality,
        max_len=args.max_len,
        epochs=args.epochs,
        lr=args.lr,
        batch_size=args.batch_size,
        grad_accum=args.grad_accum,
        limit=args.limit,
        dry_run=args.dry_run,
    )
    if args.model:
        tc.model = args.model
    try:
        summary = run_sft(tc)
    except (OSError, ValueError) as exc:
        print(f"[train] {exc}", file=sys.stderr)
        return EXIT_ERROR
    for key, value in summary.items():
        print(f"{key:<20} {value}")
    return EXIT_OK


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        cfg = Config.load(args.config)
    except ConfigError as exc:
        print(f"[config] {exc}", file=sys.stderr)
        return EXIT_ERROR

    if args.command == "doctor":
        return cmd_doctor(cfg, args.json)
    if args.command == "run":
        return cmd_run(cfg, args)
    if args.command == "evaluate":
        return cmd_evaluate(cfg, args)
    if args.command == "data":
        return cmd_data(cfg, args)
    if args.command == "train":
        return cmd_train(cfg, args)
    return EXIT_ERROR


if __name__ == "__main__":
    raise SystemExit(main())

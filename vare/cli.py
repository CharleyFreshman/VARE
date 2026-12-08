"""命令行入口：python -m vare <command>。"""

from __future__ import annotations

import argparse
import json
import sys
import time

from vare.agent.loop import AgentLoop, load_mock_script
from vare.agent.model import ModelClient
from vare.agent.tools import Workspace
from vare.config import Config, ConfigError
from vare.evaluation.metrics import TaskOutcome, write_report
from vare.runner.harness import run_suite, run_task
from vare.runner.task import Task, TaskError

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

    evaluate = sub.add_parser("evaluate", help="运行任务集并汇总指标")
    evaluate.add_argument("--suite", default="w1", help="任务集名称，默认 w1")
    evaluate.add_argument("--tasks", default=None, help="逗号分隔的任务 ID 子集")
    evaluate.add_argument("--keep", action="store_true", help="保留隔离工作区用于排查")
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
        outcome = run_task(cfg, task, model=model, keep=args.keep)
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
        f"{o.wall_clock_s:>7.1f}s  {o.stop_reason}",
        flush=True,
    )


def cmd_evaluate(cfg: Config, args: argparse.Namespace) -> int:
    task_ids = [t.strip() for t in args.tasks.split(",") if t.strip()] if args.tasks else None
    print(
        f"{'task':<10} {'ok':<4} {'pub':<4} {'hid':<4} {'steps':>5} {'tools':>6} "
        f"{'tokens':>8} {'cost$':>9}  {'wall':>8}  stop",
        flush=True,
    )
    try:
        report = run_suite(cfg, suite=args.suite, task_ids=task_ids, keep=args.keep, on_result=_print_row)
    except (TaskError, ConfigError) as exc:
        print(f"[evaluate] {exc}", file=sys.stderr)
        return EXIT_ERROR

    print("\n指标")
    for key, value in report.metrics.items():
        print(f"{key:<22} {value}")

    stamp = time.strftime("%Y%m%d-%H%M%S")
    path = cfg.resolve(cfg.runner.experiments_dir) / f"{stamp}-{args.suite}" / "report.json"
    write_report(report, path)
    print(f"\n报告 {path}")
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
    return EXIT_ERROR


if __name__ == "__main__":
    raise SystemExit(main())

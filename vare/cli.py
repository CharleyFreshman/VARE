"""命令行入口：python -m vare <command>。"""

from __future__ import annotations

import argparse
import json
import sys

from vare.agent.loop import AgentLoop, load_mock_script
from vare.agent.model import ModelClient
from vare.agent.tools import Workspace
from vare.config import Config, ConfigError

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
    run.add_argument("--task", default=None, help="任务 ID，例如 task_001（Day 5 起可用）")
    run.add_argument("--goal", default=None, help="任务目标描述")
    run.add_argument("--path", default=".", help="工作区路径，默认配置中的 tools.root")
    run.add_argument("--mock", default=None, help="JSON 脚本路径，用 MockModel 离线运行")

    evaluate = sub.add_parser("evaluate", help="运行任务集并汇总指标")
    evaluate.add_argument("--suite", default="w1", help="任务集名称，默认 w1")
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


def cmd_run(cfg: Config, args: argparse.Namespace) -> int:
    if args.task:
        print("[run] 按任务清单运行在 Day 5 交付，当前请用 --goal + --path", file=sys.stderr)
        return EXIT_ERROR
    if not args.goal:
        print("[run] 缺少 --goal 或 --task", file=sys.stderr)
        return EXIT_ERROR
    root = cfg.resolve(args.path)
    if not root.is_dir():
        print(f"[run] 工作区不存在: {root}", file=sys.stderr)
        return EXIT_ERROR
    try:
        model = load_mock_script(args.mock) if args.mock else ModelClient(cfg)
    except (OSError, ValueError, ConfigError) as exc:
        print(f"[run] 模型初始化失败: {exc}", file=sys.stderr)
        return EXIT_ERROR

    workspace = Workspace.from_config(cfg, root)
    result = AgentLoop(cfg, model, workspace).run(args.goal, task_id=args.task)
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
        print("[evaluate] 尚未实现（Day 5 交付）", file=sys.stderr)
        return EXIT_ERROR
    return EXIT_ERROR


if __name__ == "__main__":
    raise SystemExit(main())

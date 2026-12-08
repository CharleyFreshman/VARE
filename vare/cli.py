"""命令行入口：python -m vare <command>。"""

from __future__ import annotations

import argparse
import json
import sys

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
    run.add_argument("--task", required=True, help="任务 ID，例如 task_001")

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


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        cfg = Config.load(args.config)
    except ConfigError as exc:
        print(f"[config] {exc}", file=sys.stderr)
        return EXIT_ERROR

    if args.command == "doctor":
        return cmd_doctor(cfg, args.json)

    if args.command in {"run", "evaluate"}:
        print(f"[{args.command}] 尚未实现（Day 3/5 交付），当前仅完成 Day 1 配置与骨架", file=sys.stderr)
        return EXIT_ERROR

    return EXIT_ERROR


if __name__ == "__main__":
    raise SystemExit(main())

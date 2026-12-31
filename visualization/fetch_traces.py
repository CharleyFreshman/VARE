"""把 W4 记忆实验的逐次运行轨迹从 Vanda 取回本地 logs/，供回放页使用。

用法：
    python visualization/fetch_traces.py               # 正/负迁移 + 早停相关运行
    python visualization/fetch_traces.py --all         # 全部 60 对 × 3 臂
    python visualization/fetch_traces.py --host user@host
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "experiments" / "20261230-gate-merged-report.json"
LOGS = ROOT / "logs"


def wanted_runs(all_pairs: bool) -> list[str]:
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    runs: set[str] = set()
    if all_pairs:
        for pair in report.get("pairs") or []:
            for arm, row in pair.items():
                if isinstance(row, dict) and row.get("run_id"):
                    runs.add(row["run_id"])
    else:
        for key in ("negative_transfer", "positive_transfer"):
            for row in report.get(key) or []:
                for k in ("run_id_arm", "run_id_base"):
                    if row.get(k):
                        runs.add(row[k])
    return sorted(runs)


def main() -> int:
    parser = argparse.ArgumentParser(description="抓取 W4 轨迹")
    parser.add_argument("--host", default="songsifan@vanda.nus.edu.sg")
    parser.add_argument("--remote-logs", default="~/vare/logs")
    parser.add_argument("--all", action="store_true", help="取全部配对运行，默认只取迁移案例")
    args = parser.parse_args()

    runs = wanted_runs(args.all)
    missing = [r for r in runs if not (LOGS / r / "trajectory.jsonl").exists()]
    print(f"目标运行 {len(runs)} 个，本地已有 {len(runs) - len(missing)} 个，待取 {len(missing)} 个")
    if not missing:
        return 0

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        names = tmp_path / "runs.txt"
        names.write_text("\n".join(missing), encoding="utf-8")
        subprocess.run(
            ["scp", str(names), f"{args.host}:/tmp/vare_runs.txt"],
            check=True,
        )
        tar_cmd = f"cd {args.remote_logs} && tar czf /tmp/vare_traces.tgz -T /tmp/vare_runs.txt"
        subprocess.run(["ssh", args.host, tar_cmd], check=True)
        archive = tmp_path / "traces.tgz"
        subprocess.run(["scp", f"{args.host}:/tmp/vare_traces.tgz", str(archive)], check=True)
        subprocess.run(["tar", "xzf", str(archive), "-C", str(LOGS)], check=True)
        subprocess.run(["ssh", args.host, "rm -f /tmp/vare_traces.tgz /tmp/vare_runs.txt"], check=False)

    got = sum(1 for r in missing if (LOGS / r / "trajectory.jsonl").exists())
    print(f"已落盘 {got}/{len(missing)} → {LOGS}")
    if got < len(missing):
        print("部分运行在远端不存在（被 Vanda 清理），回放链接会保持为空", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

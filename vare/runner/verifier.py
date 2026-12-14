"""Verifier：跑公开测试与隐藏测试，解析 pytest 结果。

隐藏测试复制到工作区之外的临时目录执行，PYTHONPATH 指向工作区，Agent 全程看不到测试内容。
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from pydantic import BaseModel, Field

from vare.agent.tools import truncate
from vare.config import Config
from vare.execution import CONTAINER_EXTRA, CONTAINER_ROOT, docker_command, ensure_docker

COUNT_RE = re.compile(r"\b(\d+) (passed|failed|errors?|skipped|xpassed|xfailed)\b")
FAILED_RE = re.compile(r"^(?:FAILED|ERROR) (\S+)", re.MULTILINE)
PYTEST_BASE_ARGS = ["-q", "--no-header", "--tb=short", "-rf", "-p", "no:cacheprovider"]


class TestSummary(BaseModel):
    passed: int = 0
    failed: int = 0
    errors: int = 0
    skipped: int = 0
    failed_tests: list[str] = Field(default_factory=list)

    @property
    def ok(self) -> bool:
        return self.failed == 0 and self.errors == 0


class VerificationResult(BaseModel):
    ok: bool
    exit_code: int
    summary: TestSummary
    output: str
    duration_s: float = 0.0


def parse_pytest_output(text: str, exit_code: int = 0) -> TestSummary:
    summary = TestSummary()
    for num, kind in COUNT_RE.findall(text):
        count = int(num)
        if kind == "passed" or kind == "xpassed":
            summary.passed += count
        elif kind == "failed" or kind == "xfailed":
            summary.failed += count
        elif kind.startswith("error"):
            summary.errors += count
        elif kind == "skipped":
            summary.skipped += count
    summary.failed_tests = FAILED_RE.findall(text)
    if exit_code != 0 and not (summary.failed or summary.errors):
        summary.errors = max(summary.errors, 1)
    return summary


class Verifier:
    def __init__(self, cfg: Config, python: str | None = None, timeout_s: float | None = None) -> None:
        self.python = python or cfg.runner.python or sys.executable
        self.timeout_s = timeout_s or cfg.runner.test_timeout_s
        self.max_output_chars = cfg.tools.max_output_chars
        self.runner = cfg.runner
        self.backend = cfg.runner.sandbox_backend
        if self.backend == "docker":
            ensure_docker()

    def _command(self, workspace: Path, cwd: Path, targets: list[str]) -> tuple[list[str], str | None]:
        if self.backend == "docker":
            in_cwd = CONTAINER_ROOT if cwd == workspace else CONTAINER_EXTRA
            mounts = {CONTAINER_ROOT: workspace}
            if in_cwd != CONTAINER_ROOT:
                mounts[in_cwd] = cwd
            argv = [
                "python", "-m", "pytest", *PYTEST_BASE_ARGS,
                f"--rootdir={in_cwd}", *(targets or ["."]),
            ]
            env = {
                "PYTHONPATH": f"{CONTAINER_ROOT}:{CONTAINER_ROOT}/src",
                "PYTHONDONTWRITEBYTECODE": "1",
                "PYTHONIOENCODING": "utf-8",
            }
            return docker_command(self.runner, argv, mounts, in_cwd, env), None
        cmd = [self.python, "-m", "pytest", *PYTEST_BASE_ARGS, f"--rootdir={cwd}", *(targets or ["."])]
        return cmd, str(cwd)

    def _run(self, workspace: Path, cwd: Path, targets: list[str]) -> VerificationResult:
        workspace = Path(workspace).resolve()
        cwd = Path(cwd).resolve()
        cmd, run_cwd = self._command(workspace, cwd, targets)
        env = dict(os.environ)
        env.pop("PYTEST_ADDOPTS", None)
        if self.backend != "docker":
            # 真实仓库任务把模块放在 repo/src 下，隐藏测试在工作区外执行时靠这里 import
            paths = [str(workspace)]
            if (workspace / "src").is_dir():
                paths.append(str(workspace / "src"))
            env["PYTHONPATH"] = os.pathsep.join(paths) + os.pathsep + env.get("PYTHONPATH", "")
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            env["PYTHONIOENCODING"] = "utf-8"
        started = time.monotonic()
        try:
            proc = subprocess.run(
                cmd,
                cwd=run_cwd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=self.timeout_s,
                env=env,
            )
        except FileNotFoundError:
            return VerificationResult(
                ok=False,
                exit_code=-1,
                summary=TestSummary(errors=1),
                output=f"找不到可执行文件（后端 {self.backend}）: {cmd[0]}",
            )
        except subprocess.TimeoutExpired as exc:
            parts = []
            for chunk in (exc.stdout, exc.stderr):
                if isinstance(chunk, bytes):
                    chunk = chunk.decode("utf-8", errors="replace")
                parts.append(chunk or "")
            partial = "".join(parts)
            return VerificationResult(
                ok=False,
                exit_code=-1,
                summary=TestSummary(errors=1),
                output=f"测试超时 {self.timeout_s}s\n{truncate(partial, self.max_output_chars, 'tail')}",
                duration_s=round(time.monotonic() - started, 3),
            )
        output = f"{proc.stdout}{proc.stderr}".strip()
        return VerificationResult(
            ok=proc.returncode == 0,
            exit_code=proc.returncode,
            summary=parse_pytest_output(output, proc.returncode),
            output=truncate(output, self.max_output_chars, "tail"),
            duration_s=round(time.monotonic() - started, 3),
        )

    def run_public(self, workspace: Path) -> VerificationResult:
        """跑工作区内 Agent 可见的测试。"""
        return self._run(workspace, Path(workspace), [])

    def run_hidden(self, hidden_dir: Path, workspace: Path) -> VerificationResult:
        """把隐藏测试复制到工作区外执行，避免泄露给 Agent。"""
        hidden_dir = Path(hidden_dir)
        if not hidden_dir.is_dir():
            return VerificationResult(
                ok=False,
                exit_code=-1,
                summary=TestSummary(errors=1),
                output=f"缺少隐藏测试目录: {hidden_dir}",
            )
        with tempfile.TemporaryDirectory(prefix="vare-hidden-") as tmp:
            target = Path(tmp) / "hidden"
            shutil.copytree(
                hidden_dir,
                target,
                ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache", ".git"),
            )
            result = self._run(workspace, Path(tmp), ["hidden"])
        leaked = [p.name for p in Path(workspace).rglob("test_*hidden*")]
        if leaked:
            result = result.model_copy(
                update={"ok": False, "output": result.output + f"\n[警告] 工作区出现隐藏测试文件: {leaked}"}
            )
        return result

"""隔离工作区：复制任务代码到独立目录，git 记录基线与改动，跑完可重置/清理。

本机无 Docker，隔离靠：独立目录 + 独立 git 基线 + 工具边界 + 隐藏测试不落地到工作区。
"""

from __future__ import annotations

import os
import shutil
import stat
import subprocess
import time
from pathlib import Path

GIT_ID = ["-c", "user.name=vare", "-c", "user.email=vare@local"]


def _rm_error(func, path, _exc) -> None:
    """Windows 上 git 对象为只读，删除前先去掉只读位。"""
    try:
        os.chmod(path, stat.S_IWRITE)
        func(path)
    except OSError:
        pass


def _rmtree(path: Path) -> None:
    if Path(path).exists():
        shutil.rmtree(path, onexc=_rm_error)


class SandboxError(RuntimeError):
    """工作区创建或 git 操作失败。"""


def _git(cwd: Path, *args: str, check: bool = True) -> str:
    try:
        proc = subprocess.run(
            ["git", *args],
            cwd=cwd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except OSError as exc:
        raise SandboxError(f"git {' '.join(args)} 无法执行: {exc}") from exc
    if check and proc.returncode != 0:
        raise SandboxError(f"git {' '.join(args)} 失败: {proc.stderr.strip()[:500]}")
    return proc.stdout


class Sandbox:
    def __init__(self, workdir: Path, source_repo: Path, keep: bool = False) -> None:
        self.workdir = Path(workdir).resolve()
        self.repo = self.workdir / "repo"
        self.source_repo = Path(source_repo).resolve()
        self.keep = keep
        self.baseline_sha = ""

    @classmethod
    def create(
        cls,
        workdir_root: Path,
        task_id: str,
        source_repo: Path,
        run_id: str | None = None,
        keep: bool = False,
    ) -> "Sandbox":
        run_id = run_id or f"{task_id}-{time.strftime('%Y%m%d-%H%M%S')}"
        sandbox = cls(Path(workdir_root) / run_id, source_repo, keep=keep)
        _rmtree(sandbox.workdir)
        sandbox.workdir.mkdir(parents=True)
        shutil.copytree(
            sandbox.source_repo,
            sandbox.repo,
            ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc", ".pytest_cache"),
        )
        sandbox.init_baseline()
        return sandbox

    def init_baseline(self) -> None:
        self._ensure_ignore()
        _git(self.repo, "init", "-q")
        _git(self.repo, "add", "-A")
        _git(self.repo, *GIT_ID, "commit", "-q", "-m", "baseline")
        self.baseline_sha = _git(self.repo, "rev-parse", "HEAD").strip()

    def _ensure_ignore(self) -> None:
        """忽略解释器缓存，避免 diff 里混入 __pycache__ 噪音。"""
        if not self.repo.is_dir():
            return
        ignore = self.repo / ".gitignore"
        current = ignore.read_text(encoding="utf-8") if ignore.exists() else ""
        lines = set(current.splitlines())
        extra = [p for p in ("__pycache__/", "*.pyc", ".pytest_cache/") if p not in lines]
        if extra:
            ignore.write_text(current + "\n".join(extra) + "\n", encoding="utf-8")

    def diff(self) -> str:
        _git(self.repo, "add", "-A")
        return _git(self.repo, "diff", "--cached", "--no-color", self.baseline_sha or "HEAD")

    def changed_files(self) -> list[str]:
        _git(self.repo, "add", "-A")
        out = _git(
            self.repo,
            "diff",
            "--cached",
            "--name-status",
            "--no-color",
            self.baseline_sha or "HEAD",
        )
        return [line for line in out.splitlines() if line.strip()]

    def reset(self) -> None:
        self.rollback(self.baseline_sha or "HEAD")

    def commit(self, message: str = "snapshot") -> str:
        """把当前工作区固化为快照，返回 commit sha（Recovery 回滚锚点）。"""
        _git(self.repo, "add", "-A")
        _git(self.repo, *GIT_ID, "commit", "-q", "--allow-empty", "-m", message)
        return _git(self.repo, "rev-parse", "HEAD").strip()

    def rollback(self, sha: str) -> None:
        _git(self.repo, "reset", "-q", "--hard", sha)
        _git(self.repo, "clean", "-qfd")

    def cleanup(self) -> None:
        if not self.keep:
            _rmtree(self.workdir)

    def __enter__(self) -> "Sandbox":
        return self

    def __exit__(self, *exc: object) -> None:
        self.cleanup()

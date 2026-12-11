"""命令执行后端：local 直接跑，docker 放进无网络、限资源的容器里跑。

Docker 后端把工作区可写挂到 /workspace，其余挂载只读，根文件系统只读 + /tmp 为 tmpfs，
禁网、限 CPU/内存/PID，不可信代码碰不到宿主环境。daemon 不可用时报错，不静默降级到 local。
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from vare.config import RunnerConfig

CONTAINER_ROOT = "/workspace"
CONTAINER_EXTRA = "/extra"


class DockerError(RuntimeError):
    """Docker 不可用。"""


def docker_ready() -> bool:
    if shutil.which("docker") is None:
        return False
    try:
        proc = subprocess.run(
            ["docker", "info", "--format", "{{.ServerVersion}}"],
            capture_output=True,
            text=True,
            timeout=15,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    return proc.returncode == 0 and bool(proc.stdout.strip())


def ensure_docker() -> None:
    if shutil.which("docker") is None:
        raise DockerError("找不到 docker 命令，sandbox_backend=docker 需要 Docker CLI")
    try:
        proc = subprocess.run(
            ["docker", "info", "--format", "{{.ServerVersion}}"],
            capture_output=True,
            text=True,
            timeout=15,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise DockerError(f"Docker 检查失败: {exc}") from exc
    if proc.returncode != 0:
        raise DockerError("Docker daemon 不可用: " + (proc.stderr or proc.stdout).strip()[:300])


def docker_command(
    runner: RunnerConfig,
    argv: list[str],
    mounts: dict[str, Path],
    cwd: str,
    env: dict[str, str],
) -> list[str]:
    """把 argv 包进 docker run，mounts 为 容器路径 -> 宿主路径。"""
    cmd = [
        "docker",
        "run",
        "--rm",
        "--network",
        "none",
        f"--cpus={runner.docker_cpus}",
        f"--memory={runner.docker_memory}",
        f"--pids-limit={runner.docker_pids_limit}",
        "--security-opt",
        "no-new-privileges",
        "--read-only",
        "--tmpfs",
        "/tmp:rw,size=256m",
    ]
    if runner.docker_user:
        cmd += ["--user", runner.docker_user]
    for target, host in mounts.items():
        cmd += ["-v", f"{Path(host).resolve()}:{target}"]
    cmd += ["-w", cwd]
    for key, value in env.items():
        cmd += ["-e", f"{key}={value}"]
    cmd += [runner.docker_image, *argv]
    return cmd


__all__ = [
    "CONTAINER_EXTRA",
    "CONTAINER_ROOT",
    "DockerError",
    "docker_command",
    "docker_ready",
    "ensure_docker",
]

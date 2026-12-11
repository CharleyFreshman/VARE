import subprocess

import pytest

from vare.agent.tools import Workspace
from vare.config import Config
from vare.execution import (
    CONTAINER_ROOT,
    DockerError,
    docker_command,
    docker_ready,
    ensure_docker,
)
from vare.runner.verifier import Verifier


def _runner(**kw):
    return Config(runner=kw).runner


def test_docker_command_isolates_and_limits(tmp_path):
    runner = _runner(
        sandbox_backend="docker",
        docker_image="img:1",
        docker_cpus=1.5,
        docker_memory="512m",
        docker_pids_limit=64,
    )
    cmd = docker_command(
        runner,
        ["python", "-c", "print(1)"],
        {CONTAINER_ROOT: tmp_path},
        CONTAINER_ROOT,
        {"PYTHONPATH": CONTAINER_ROOT},
    )
    assert cmd[:2] == ["docker", "run"]
    assert cmd[cmd.index("--network") + 1] == "none"
    assert "--cpus=1.5" in cmd
    assert "--memory=512m" in cmd
    assert "--pids-limit=64" in cmd
    assert "--read-only" in cmd
    assert f"{tmp_path.resolve()}:{CONTAINER_ROOT}" in cmd
    assert cmd[cmd.index("-w") + 1] == CONTAINER_ROOT
    assert "PYTHONPATH=/workspace" in cmd
    assert cmd[cmd.index("img:1") + 1 :] == ["python", "-c", "print(1)"]


def test_ensure_docker_reports_missing_cli(monkeypatch):
    monkeypatch.setattr("vare.execution.shutil.which", lambda _name: None)
    with pytest.raises(DockerError, match="docker 命令"):
        ensure_docker()


def test_verifier_rejects_docker_without_daemon(monkeypatch):
    monkeypatch.setattr("vare.execution.shutil.which", lambda _name: None)
    cfg = Config(runner={"sandbox_backend": "docker"})
    with pytest.raises(DockerError):
        Verifier(cfg)


def test_run_tests_rejects_docker_without_daemon(monkeypatch, tmp_path):
    monkeypatch.setattr("vare.execution.shutil.which", lambda _name: None)
    cfg = Config(runner={"sandbox_backend": "docker"}, tools={"root": str(tmp_path)})
    ws = Workspace.from_config(cfg, tmp_path)
    from vare.agent.tools import TestArgs, run_tests

    with pytest.raises(DockerError):
        run_tests(ws, TestArgs())


def test_unknown_backend_rejected():
    with pytest.raises(Exception):
        Config(runner={"sandbox_backend": "kvm"})


@pytest.mark.skipif(not docker_ready(), reason="Docker daemon 不可用")
def test_docker_command_runs_python(tmp_path):
    runner = _runner(sandbox_backend="docker", docker_image="vare-sandbox:latest")
    (tmp_path / "hello.py").write_text("print('ok')", encoding="utf-8")
    cmd = docker_command(
        runner, ["python", "hello.py"], {CONTAINER_ROOT: tmp_path}, CONTAINER_ROOT, {}
    )
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    assert proc.returncode == 0 and "ok" in proc.stdout

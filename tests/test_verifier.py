import pytest

from helpers import build_task
from vare.config import Config
from vare.runner.sandbox import Sandbox
from vare.runner.task import Task
from vare.runner.verifier import Verifier, parse_pytest_output


@pytest.fixture
def cfg():
    return Config()


def test_parse_summary_variants():
    assert parse_pytest_output("1 passed in 0.02s", 0).passed == 1
    mixed = parse_pytest_output("2 failed, 3 passed, 1 skipped in 0.1s", 1)
    assert (mixed.passed, mixed.failed, mixed.skipped) == (3, 2, 1)
    assert not mixed.ok


def test_parse_failed_names_and_error_only():
    text = "FAILED test_a.py::test_x - assert 1 == 2\nERROR test_b.py::test_y\n1 error in 0.1s"
    summary = parse_pytest_output(text, 1)
    assert "test_a.py::test_x" in summary.failed_tests
    assert "test_b.py::test_y" in summary.failed_tests
    assert summary.errors == 1


def test_exit_code_without_counts_treated_as_error():
    summary = parse_pytest_output("collected 0 items", 5)
    assert summary.errors >= 1 and not summary.ok


def test_public_tests_fail_then_pass(tmp_path, cfg):
    task = Task.load(build_task(tmp_path))
    sandbox = Sandbox.create(tmp_path / "ws", task.id, task.repo_dir)
    verifier = Verifier(cfg)

    before = verifier.run_public(sandbox.repo)
    assert not before.ok and before.summary.failed >= 1

    (sandbox.repo / "calc.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
    after = verifier.run_public(sandbox.repo)
    assert after.ok and after.summary.passed >= 1


def test_hidden_tests_fail_then_pass(tmp_path, cfg):
    task = Task.load(build_task(tmp_path))
    sandbox = Sandbox.create(tmp_path / "ws", task.id, task.repo_dir)
    verifier = Verifier(cfg)

    before = verifier.run_hidden(task.hidden_dir, sandbox.repo)
    assert not before.ok

    (sandbox.repo / "calc.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
    after = verifier.run_hidden(task.hidden_dir, sandbox.repo)
    assert after.ok, after.output


def test_hidden_tests_never_land_in_workspace(tmp_path, cfg):
    task = Task.load(build_task(tmp_path))
    sandbox = Sandbox.create(tmp_path / "ws", task.id, task.repo_dir)
    Verifier(cfg).run_hidden(task.hidden_dir, sandbox.repo)
    names = {p.name for p in sandbox.workdir.rglob("*")}
    assert "test_hidden_add.py" not in names
    assert "hidden_tests" not in names


def test_hidden_dir_missing(tmp_path, cfg):
    task = Task.load(build_task(tmp_path))
    result = Verifier(cfg).run_hidden(tmp_path / "nope", task.repo_dir)
    assert not result.ok and "缺少隐藏测试目录" in result.output


def test_import_error_reported_as_failure(tmp_path, cfg):
    task = Task.load(build_task(tmp_path))
    (task.repo_dir / "calc.py").write_text("def add(a, b):\n    raise SystemExit\n", encoding="utf-8")
    sandbox = Sandbox.create(tmp_path / "ws", task.id, task.repo_dir)
    result = Verifier(cfg).run_hidden(task.hidden_dir, sandbox.repo)
    assert not result.ok
    assert result.exit_code != 0


def test_verifier_timeout(tmp_path, cfg):
    task = Task.load(build_task(tmp_path))
    (task.repo_dir / "test_slow.py").write_text(
        "import time\n\n\ndef test_slow():\n    time.sleep(5)\n", encoding="utf-8"
    )
    sandbox = Sandbox.create(tmp_path / "ws", task.id, task.repo_dir)
    result = Verifier(cfg, timeout_s=1).run_public(sandbox.repo)
    assert not result.ok and "超时" in result.output

import hashlib

import pytest

from vare.runner.sandbox import Sandbox, SandboxError


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.fixture
def source_repo(tmp_path):
    repo = tmp_path / "src" / "repo"
    repo.mkdir(parents=True)
    (repo / "calc.py").write_text("def add(a, b):\n    return a - b\n", encoding="utf-8")
    (repo / "notes.md").write_text("hello\n", encoding="utf-8")
    return repo


def test_create_copies_and_commits_baseline(tmp_path, source_repo):
    sandbox = Sandbox.create(tmp_path / "ws", "task_001", source_repo)
    assert (sandbox.repo / "calc.py").exists()
    assert sandbox.baseline_sha and len(sandbox.baseline_sha) >= 7
    assert (sandbox.repo / ".git").exists()
    assert not (source_repo / ".git").exists()


def test_edits_do_not_touch_source(tmp_path, source_repo):
    before = digest(source_repo / "calc.py")
    sandbox = Sandbox.create(tmp_path / "ws", "task_001", source_repo)
    (sandbox.repo / "calc.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
    assert digest(source_repo / "calc.py") == before


def test_diff_records_modification_and_new_file(tmp_path, source_repo):
    sandbox = Sandbox.create(tmp_path / "ws", "task_001", source_repo)
    (sandbox.repo / "calc.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
    (sandbox.repo / "extra.py").write_text("X = 1\n", encoding="utf-8")
    diff = sandbox.diff()
    assert "-    return a - b" in diff and "+    return a + b" in diff
    assert "extra.py" in diff
    changed = sandbox.changed_files()
    assert any("calc.py" in line for line in changed)
    assert any("extra.py" in line for line in changed)


def test_reset_restores_baseline(tmp_path, source_repo):
    sandbox = Sandbox.create(tmp_path / "ws", "task_001", source_repo)
    (sandbox.repo / "calc.py").write_text("broken\n", encoding="utf-8")
    (sandbox.repo / "extra.py").write_text("X = 1\n", encoding="utf-8")
    sandbox.reset()
    assert "return a - b" in (sandbox.repo / "calc.py").read_text(encoding="utf-8")
    assert not (sandbox.repo / "extra.py").exists()
    assert sandbox.diff().strip() == ""


def test_commit_and_rollback_snapshot(tmp_path, source_repo):
    sandbox = Sandbox.create(tmp_path / "ws", "task_001", source_repo)
    (sandbox.repo / "calc.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
    sha = sandbox.commit("best")
    assert sha != sandbox.baseline_sha
    (sandbox.repo / "calc.py").write_text("broken\n", encoding="utf-8")
    sandbox.rollback(sha)
    assert "return a + b" in (sandbox.repo / "calc.py").read_text(encoding="utf-8")
    # diff 以 baseline 为基准，快照里已提交的改动仍算改动
    assert any("calc.py" in line for line in sandbox.changed_files())


def test_commit_allows_empty_snapshot(tmp_path, source_repo):
    sandbox = Sandbox.create(tmp_path / "ws", "task_001", source_repo)
    sha = sandbox.commit("noop")
    assert sha != sandbox.baseline_sha


def test_cleanup_and_keep(tmp_path, source_repo):
    sandbox = Sandbox.create(tmp_path / "ws", "task_001", source_repo)
    sandbox.cleanup()
    assert not sandbox.workdir.exists()

    kept = Sandbox.create(tmp_path / "ws", "task_002", source_repo, keep=True)
    kept.cleanup()
    assert kept.workdir.exists()


def test_context_manager_cleans(tmp_path, source_repo):
    with Sandbox.create(tmp_path / "ws", "task_003", source_repo) as sandbox:
        workdir = sandbox.workdir
        assert workdir.exists()
    assert not workdir.exists()


def test_repeated_runs_are_independent(tmp_path, source_repo):
    first = Sandbox.create(tmp_path / "ws", "task_001", source_repo, run_id="r1")
    (first.repo / "calc.py").write_text("dirty\n", encoding="utf-8")
    second = Sandbox.create(tmp_path / "ws", "task_001", source_repo, run_id="r2")
    assert "return a - b" in (second.repo / "calc.py").read_text(encoding="utf-8")


def test_pycache_ignored_in_diff(tmp_path, source_repo):
    sandbox = Sandbox.create(tmp_path / "ws", "task_001", source_repo)
    cache = sandbox.repo / "__pycache__"
    cache.mkdir()
    (cache / "calc.cpython-313.pyc").write_bytes(b"\x00")
    assert sandbox.changed_files() == []


def test_git_failure_raises(tmp_path, source_repo):
    sandbox = Sandbox(workdir=tmp_path / "ws" / "bad", source_repo=source_repo)
    with pytest.raises(SandboxError):
        sandbox.init_baseline()

import json
import shutil
from pathlib import Path

import pytest

from vare.config import Config
from vare.runner.task import Task, list_tasks
from vare.runner.verifier import Verifier

BENCH = Path(__file__).resolve().parent.parent / "benchmark"
TASK_IDS = list_tasks(BENCH)


def test_manifest_matches_task_dirs():
    manifest = json.loads((BENCH / "manifest.json").read_text(encoding="utf-8"))
    ids = [entry["id"] for entry in manifest["tasks"]]
    assert ids == TASK_IDS
    assert len(ids) == 56
    assert manifest["suite"] == "w3"


def test_manifest_entries_match_task_json():
    manifest = json.loads((BENCH / "manifest.json").read_text(encoding="utf-8"))
    for entry in manifest["tasks"]:
        meta = json.loads(
            (BENCH / "tasks" / entry["id"] / "task.json").read_text(encoding="utf-8")
        )
        assert meta["id"] == entry["id"]
        assert meta["title"] == entry["title"]
        assert meta["difficulty"] in {"easy", "medium", "hard"}
        assert meta["tags"]
        assert len(meta["description"]) > 10
        assert entry["level"] in {"L1", "L2", "L3", "L4"}


def test_levels_split():
    manifest = json.loads((BENCH / "manifest.json").read_text(encoding="utf-8"))
    levels = [entry["level"] for entry in manifest["tasks"]]
    assert levels.count("L1") == 24
    assert levels.count("L2") == 4
    assert levels.count("L3") == 15
    assert levels.count("L4") == 13


def test_smoke_subset():
    manifest = json.loads((BENCH / "manifest.json").read_text(encoding="utf-8"))
    smoke = [entry["id"] for entry in manifest["tasks"] if entry.get("smoke")]
    assert smoke == ["task_001", "task_006", "task_010", "task_023", "task_027"]
    assert all(entry["level"] == "L1" for entry in manifest["tasks"] if entry.get("smoke"))


def test_task_structure():
    for task_id in TASK_IDS:
        task = Task.load(BENCH / "tasks" / task_id)
        assert list(task.repo_dir.glob("test_*.py")), f"{task_id} 缺少公开测试"
        assert list(task.hidden_dir.glob("test_*.py")), f"{task_id} 缺少隐藏测试"
        solution = task.path / "solution"
        assert solution.is_dir(), f"{task_id} 缺少参考解"
        repo_files = {p.name for p in task.repo_dir.iterdir() if p.is_file()}
        assert {p.name for p in solution.iterdir() if p.is_file()} <= repo_files


@pytest.mark.parametrize("task_id", TASK_IDS)
def test_task_initially_failing_then_solvable(tmp_path, task_id):
    cfg = Config()
    verifier = Verifier(cfg)
    task = Task.load(BENCH / "tasks" / task_id)
    work = tmp_path / "repo"
    shutil.copytree(task.repo_dir, work)

    assert not verifier.run_public(work).ok, f"{task_id} 初始公开测试不应通过"

    for path in (task.path / "solution").iterdir():
        if path.is_file():
            shutil.copy2(path, work / path.name)

    public = verifier.run_public(work)
    hidden = verifier.run_hidden(task.hidden_dir, work)
    assert public.ok, f"{task_id} 参考解下公开测试仍失败:\n{public.output}"
    assert hidden.ok, f"{task_id} 参考解下隐藏测试仍失败:\n{hidden.output}"


def test_suite_has_varied_types():
    metas = [
        json.loads((BENCH / "tasks" / tid / "task.json").read_text(encoding="utf-8"))
        for tid in TASK_IDS
    ]
    tags = {tag for meta in metas for tag in meta["tags"]}
    assert {"bugfix", "feature", "cross-file", "data-processing"} <= tags

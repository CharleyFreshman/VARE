import json
import shutil

import pytest

from helpers import build_task
from vare.runner.task import Task, TaskError, list_tasks, select_tasks


def test_load_task(tmp_path):
    task = Task.load(build_task(tmp_path))
    assert task.id == "task_001"
    assert task.repo_dir.is_dir() and (task.repo_dir / "calc.py").exists()
    assert task.hidden_dir.is_dir()
    assert task.tags == ["bugfix"]


def test_load_from_benchmark(tmp_path):
    build_task(tmp_path)
    task = Task.from_benchmark(tmp_path / "benchmark", "task_001")
    assert task.description.startswith("add 返回了减法")
    assert list_tasks(tmp_path / "benchmark") == ["task_001"]


def test_unknown_task_raises(tmp_path):
    build_task(tmp_path)
    with pytest.raises(TaskError, match="任务不存在"):
        Task.from_benchmark(tmp_path / "benchmark", "task_999")


def test_missing_meta_raises(tmp_path):
    empty = tmp_path / "benchmark" / "tasks" / "task_002"
    (empty / "repo").mkdir(parents=True)
    with pytest.raises(TaskError, match="缺少 task.json"):
        Task.load(empty)


def test_missing_repo_dir_raises(tmp_path):
    task_dir = build_task(tmp_path)
    shutil.rmtree(task_dir / "repo")
    with pytest.raises(TaskError, match="初始代码目录"):
        Task.load(task_dir)


def test_bad_json_raises(tmp_path):
    task_dir = build_task(tmp_path)
    (task_dir / "task.json").write_text("{bad", encoding="utf-8")
    with pytest.raises(TaskError, match="解析失败"):
        Task.load(task_dir)


def _build_bench(tmp_path, entries):
    bench = tmp_path / "benchmark"
    (bench / "tasks").mkdir(parents=True)
    (bench / "manifest.json").write_text(json.dumps({"tasks": entries}), encoding="utf-8")
    for entry in entries:
        task_dir = bench / "tasks" / entry["id"]
        task_dir.mkdir()
        (task_dir / "task.json").write_text(json.dumps({"id": entry["id"], "description": "x" * 20}), encoding="utf-8")
    return bench


def test_select_tasks_by_level_and_smoke(tmp_path):
    entries = [
        {"id": "task_001", "level": "L1"},
        {"id": "task_002", "level": "L2"},
        {"id": "task_003", "level": "L1", "smoke": True},
    ]
    bench = _build_bench(tmp_path, entries)
    assert select_tasks(bench, levels={"L2"}) == ["task_002"]
    assert select_tasks(bench, smoke=True) == ["task_003"]
    assert select_tasks(bench) == ["task_001", "task_002", "task_003"]


def test_select_tasks_requires_manifest(tmp_path):
    bench = tmp_path / "benchmark"
    (bench / "tasks").mkdir(parents=True)
    with pytest.raises(TaskError, match="manifest"):
        select_tasks(bench, levels={"L2"})


def test_select_tasks_empty_result_raises(tmp_path):
    bench = _build_bench(tmp_path, [{"id": "task_001", "level": "L1"}])
    with pytest.raises(TaskError, match="筛选后没有任务"):
        select_tasks(bench, levels={"L4"})

"""P1-10 端到端：历史经验写入 → 下一任务检索注入 → 执行验证 → 记忆更新。"""

import json

from helpers import build_task

from vare.agent.loop import bundle_to_messages
from vare.agent.model import MockModel
from vare.config import Config
from vare.memory.controller import MemoryController
from vare.memory.schemas import MemoryRecord
from vare.memory.store import EvidenceStore, MemoryStore
from vare.runner.harness import run_task
from vare.runner.task import Task
from vare.trace import read_trajectory

FIX = ["-q", "-p", "no:cacheprovider"]


def make_cfg(tmp_path):
    cfg = Config()
    cfg.agent.max_steps = 6
    cfg.runner.benchmark_dir = str(tmp_path / "benchmark")
    cfg.runner.workdir_root = str(tmp_path / ".workspaces")
    cfg.runner.logs_dir = str(tmp_path / "logs")
    cfg.runner.experiments_dir = str(tmp_path / "experiments")
    cfg.runner.pytest_args = FIX
    return cfg


def fix_script():
    return MockModel(
        bundle_to_messages(
            [
                {"content": "定位", "tool_calls": [{"name": "search_files", "arguments": {"pattern": "def add"}}]},
                {"tool_calls": [{"name": "read_file", "arguments": {"path": "calc.py"}}]},
                {
                    "tool_calls": [
                        {
                            "name": "edit_file",
                            "arguments": {
                                "path": "calc.py",
                                "old_string": "    return a - b",
                                "new_string": "    return a + b",
                            },
                        }
                    ]
                },
                {"tool_calls": [{"name": "run_tests", "arguments": {}}]},
                {"content": "add 已修复并通过测试"},
            ]
        )
    )


def seed_memory(store):
    return store.put(
        MemoryRecord(
            memory_id="ep-seed",
            memory_type="episodic",
            source_run_id="run-seed",
            task_id="task_prev",
            task_family="bugfix",
            content="add 返回了减法结果，应改为加法并跑测试验证",
            summary="add 返回了减法结果，应改为加法",
            preconditions=["task_family=bugfix"],
            evidence_refs=["run-seed:hidden_ok=False"],
        )
    )


def test_no_memory_reproduces_vare_behaviour(tmp_path):
    task_dir = build_task(tmp_path)
    task = Task.load(task_dir)
    cfg = make_cfg(tmp_path)
    with MemoryStore(tmp_path / "memory.db") as store:
        ctrl = MemoryController(store, enabled=False)
        outcome = run_task(cfg, task, model=fix_script(), memory=ctrl)
        assert outcome.success
        assert store.all() == []
    records = list(read_trajectory(tmp_path / "logs" / outcome.run_id / "trajectory.jsonl"))
    start = next(r for r in records if r["type"] == "run_start")
    assert start["memory_chars"] == 0


def test_episode_written_after_verified_run(tmp_path):
    task_dir = build_task(tmp_path)
    task = Task.load(task_dir)
    cfg = make_cfg(tmp_path)
    with MemoryStore(tmp_path / "memory.db") as store:
        ctrl = MemoryController(store, evidence=EvidenceStore(tmp_path / "evidence"))
        outcome = run_task(cfg, task, model=fix_script(), memory=ctrl)
        assert outcome.success
        episodes = store.list(memory_type="episodic")
        assert len(episodes) == 1
        ep = episodes[0]
        assert ep.source_run_id == outcome.run_id
        assert ep.task_family == "bugfix"
        assert ep.success_count == 1
        assert f"{outcome.run_id}:hidden_ok=True" in ep.evidence_refs
        assert (tmp_path / "evidence" / f"{ep.memory_id}.json").exists()


def test_previous_episode_is_retrieved_and_injected(tmp_path):
    task_dir = build_task(tmp_path)
    task = Task.load(task_dir)
    cfg = make_cfg(tmp_path)
    with MemoryStore(tmp_path / "memory.db") as store:
        seed_memory(store)
        ctrl = MemoryController(store, evidence=EvidenceStore(tmp_path / "evidence"))
        outcome = run_task(cfg, task, model=fix_script(), memory=ctrl)
        assert outcome.success
        # 1) 历史经验写入了本轮轨迹（run_start 记录注入字符数）
        records = list(read_trajectory(tmp_path / "logs" / outcome.run_id / "trajectory.jsonl"))
        start = next(r for r in records if r["type"] == "run_start")
        assert start["memory_chars"] > 0
        # 2) 本轮结束后记忆库里新增一条经历，旧经验仍在
        assert {r.memory_id for r in store.all()} == {"ep-seed", f"ep-{outcome.run_id}"}
        new_ep = store.get(f"ep-{outcome.run_id}")
        assert new_ep.observed_outcome == "success"
        # 3) 快照可独立恢复
        snap = ctrl.snapshot(tmp_path / "snap")
        restored = MemoryStore.restore(snap.parent, tmp_path / "restored.db")
        try:
            assert {r.memory_id for r in restored.all()} == {"ep-seed", f"ep-{outcome.run_id}"}
        finally:
            restored.close()

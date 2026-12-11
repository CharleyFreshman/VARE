import json

import pytest

from helpers import build_task
from vare.agent.loop import bundle_to_messages
from vare.agent.model import MockModel
from vare.config import Config
from vare.runner.harness import run_suite, run_task
from vare.runner.task import Task, TaskError

FIX_SCRIPT = bundle_to_messages(
    [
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
        {"content": "已修复 add"},
    ]
)


def make_cfg(tmp_path):
    cfg = Config()
    cfg.runner.benchmark_dir = str(tmp_path / "benchmark")
    cfg.runner.workdir_root = str(tmp_path / "ws")
    cfg.runner.logs_dir = str(tmp_path / "logs")
    cfg.runner.experiments_dir = str(tmp_path / "exp")
    return cfg


def test_run_task_success(tmp_path):
    build_task(tmp_path, "task_001")
    cfg = make_cfg(tmp_path)
    task = Task.from_benchmark(cfg.resolve(cfg.runner.benchmark_dir), "task_001")
    outcome = run_task(cfg, task, model=MockModel(FIX_SCRIPT))
    assert outcome.success and outcome.public_ok and outcome.hidden_ok
    assert outcome.changed_files and outcome.diff_lines > 0
    assert outcome.hidden_passed >= 1
    assert (tmp_path / "logs" / outcome.run_id / "result.json").exists()
    assert not (tmp_path / "ws" / outcome.run_id).exists()


def test_run_task_failure_when_agent_does_nothing(tmp_path):
    build_task(tmp_path, "task_001")
    cfg = make_cfg(tmp_path)
    task = Task.from_benchmark(cfg.resolve(cfg.runner.benchmark_dir), "task_001")
    outcome = run_task(cfg, task, model=MockModel(["我不会"]))
    assert not outcome.success and not outcome.public_ok and not outcome.hidden_ok
    assert outcome.stop_reason == "completed"
    assert outcome.diff_lines == 0


def test_run_task_keep_workspace(tmp_path):
    build_task(tmp_path, "task_001")
    cfg = make_cfg(tmp_path)
    task = Task.from_benchmark(cfg.resolve(cfg.runner.benchmark_dir), "task_001")
    outcome = run_task(cfg, task, model=MockModel(["放弃"]), keep=True)
    assert (tmp_path / "ws" / outcome.run_id / "repo" / "calc.py").exists()


def test_source_repo_untouched(tmp_path):
    build_task(tmp_path, "task_001")
    cfg = make_cfg(tmp_path)
    task = Task.from_benchmark(cfg.resolve(cfg.runner.benchmark_dir), "task_001")
    before = (task.repo_dir / "calc.py").read_text(encoding="utf-8")
    run_task(cfg, task, model=MockModel(FIX_SCRIPT))
    assert (task.repo_dir / "calc.py").read_text(encoding="utf-8") == before


def test_run_suite_summary(tmp_path):
    build_task(tmp_path, "task_001")
    build_task(tmp_path, "task_002")
    cfg = make_cfg(tmp_path)
    report = run_suite(cfg, model_factory=lambda: MockModel(FIX_SCRIPT))
    assert len(report.outcomes) == 2
    assert report.metrics["success_rate"] == 1.0
    assert report.metrics["tool_call_count"] == 2
    assert report.metrics["invalid_call_rate"] == 0.0


def test_run_suite_rejects_unknown_task(tmp_path):
    build_task(tmp_path, "task_001")
    cfg = make_cfg(tmp_path)
    with pytest.raises(TaskError, match="未知任务"):
        run_suite(cfg, task_ids=["task_999"], model_factory=lambda: MockModel([]))


def test_run_suite_continues_after_task_exception(tmp_path, monkeypatch):
    """单任务抛异常只记失败记录，整批继续跑完。"""
    build_task(tmp_path, "task_001")
    build_task(tmp_path, "task_002")
    cfg = make_cfg(tmp_path)
    from vare.runner.harness import run_task as real_run

    def broken(cfg_, task, **kwargs):
        if task.id == "task_001":
            raise RuntimeError("模拟崩溃")
        return real_run(cfg_, task, **kwargs)

    monkeypatch.setattr("vare.runner.harness.run_task", broken)
    report = run_suite(cfg, model_factory=lambda: MockModel(FIX_SCRIPT))
    assert [o.task_id for o in report.outcomes] == ["task_001", "task_002"]
    failed = report.outcomes[0]
    assert failed.stop_reason == "harness_error" and "模拟崩溃" in (failed.error or "")
    assert report.outcomes[1].success
    assert report.metrics["harness_error_tasks"] == 1
    assert report.metrics["success_rate"] == pytest.approx(0.5)


class _TokenBurner:
    def chat(self, messages, tools=None, max_retries=0):
        from vare.agent.schemas import Message, ModelResponse, Usage

        return ModelResponse(
            message=Message(role="assistant", content="完成"),
            usage=Usage(prompt_tokens=300, completion_tokens=200, total_tokens=500),
        )

    def close(self):
        pass


def test_budget_overrun_recorded(tmp_path):
    """实际消耗超过预算时保留真实用量，并单独记超支量。"""
    build_task(tmp_path, "task_001")
    cfg = make_cfg(tmp_path)
    cfg.agent.token_budget = 100
    task = Task.load(tmp_path / "benchmark" / "tasks" / "task_001")
    outcome = run_task(cfg, task, model=_TokenBurner())
    assert outcome.total_tokens == 500
    assert outcome.budget_tokens_overrun == 400


def _write_manifest(tmp_path):
    (tmp_path / "benchmark" / "manifest.json").write_text(
        json.dumps(
            {
                "tasks": [
                    {"id": "task_001", "level": "L1", "smoke": True},
                    {"id": "task_002", "level": "L2"},
                ]
            }
        ),
        encoding="utf-8",
    )


def test_run_suite_filters_by_level(tmp_path):
    build_task(tmp_path, "task_001")
    build_task(tmp_path, "task_002")
    _write_manifest(tmp_path)
    cfg = make_cfg(tmp_path)
    report = run_suite(cfg, model_factory=lambda: MockModel(FIX_SCRIPT), levels={"L2"})
    assert [o.task_id for o in report.outcomes] == ["task_002"]


def test_run_suite_smoke_only(tmp_path):
    build_task(tmp_path, "task_001")
    build_task(tmp_path, "task_002")
    _write_manifest(tmp_path)
    cfg = make_cfg(tmp_path)
    report = run_suite(cfg, model_factory=lambda: MockModel(FIX_SCRIPT), smoke=True)
    assert [o.task_id for o in report.outcomes] == ["task_001"]

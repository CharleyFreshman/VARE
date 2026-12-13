import json
import textwrap
import time

import pytest

from helpers import build_task
from vare.agent.loop import bundle_to_messages
from vare.agent.model import MockModel
from vare.agent.tools import Workspace
from vare.config import Config, ConfigError
from vare.runner.harness import run_suite, run_task
from vare.runner.sandbox import Sandbox
from vare.runner.strategy import execute
from vare.runner.task import Task

DO_NOTHING = "不动"

FIX_THEN_DONE = [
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


def script(*items):
    return bundle_to_messages(list(items))


def make_cfg(tmp_path):
    cfg = Config()
    cfg.runner.benchmark_dir = str(tmp_path / "benchmark")
    cfg.runner.workdir_root = str(tmp_path / "ws")
    cfg.runner.logs_dir = str(tmp_path / "logs")
    cfg.runner.experiments_dir = str(tmp_path / "exp")
    return cfg


def _task(cfg, task_id="task_001"):
    return Task.from_benchmark(cfg.resolve(cfg.runner.benchmark_dir), task_id)


def _build_dual_task(tmp_path):
    """两道公开题：add 与 sub 都坏，便于构造"改一题→改坏一题"的退化场景。"""
    task_dir = tmp_path / "benchmark" / "tasks" / "task_777"
    repo = task_dir / "repo"
    repo.mkdir(parents=True)
    (task_dir / "task.json").write_text(
        json.dumps(
            {
                "id": "task_777",
                "title": "修复 add 与 sub",
                "description": "add 与 sub 结果错误，请修复",
                "difficulty": "easy",
                "tags": ["bugfix"],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    (repo / "calc.py").write_text(
        "def add(a, b):\n    return a - b\n\n\ndef sub(a, b):\n    return a + b\n", encoding="utf-8"
    )
    (repo / "test_calc.py").write_text(
        textwrap.dedent(
            """
            from calc import add, sub


            def test_add():
                assert add(1, 2) == 3


            def test_sub():
                assert sub(3, 1) == 2
            """
        ).lstrip(),
        encoding="utf-8",
    )
    hidden = task_dir / "hidden_tests"
    hidden.mkdir()
    (hidden / "test_hidden_calc.py").write_text(
        textwrap.dedent(
            """
            from calc import add, sub


            def test_hidden_add():
                assert add(-1, -2) == -3


            def test_hidden_sub():
                assert sub(-1, -2) == 1
            """
        ).lstrip(),
        encoding="utf-8",
    )
    return task_dir


def test_goal_suffix_appended_to_task_goal(tmp_path):
    """统一后缀（如「先跑测试再改」）必须出现在模型收到的 goal 里。"""
    build_task(tmp_path, "task_001")
    cfg = make_cfg(tmp_path)
    cfg.agent.goal_suffix = "\n请先运行测试确认失败，修改后再运行测试验证。"
    run_task(cfg, _task(cfg), model=MockModel(script({"content": "结束"})), strategy="direct")
    goals = [
        json.loads(p.read_text(encoding="utf-8"))["goal"]
        for p in (tmp_path / "logs").rglob("config.json")
    ]
    assert goals and all(g.endswith("修改后再运行测试验证。") for g in goals)


def test_direct_is_single_round(tmp_path):
    build_task(tmp_path, "task_001")
    cfg = make_cfg(tmp_path)
    outcome = run_task(cfg, _task(cfg), model=MockModel(script(*FIX_THEN_DONE)), strategy="direct")
    assert outcome.success
    assert outcome.strategy == "direct" and outcome.rounds == 1
    assert not outcome.rolled_back


def test_retry_reruns_after_failure(tmp_path):
    build_task(tmp_path, "task_001")
    cfg = make_cfg(tmp_path)
    model = MockModel(script({"content": DO_NOTHING}, *FIX_THEN_DONE))
    outcome = run_task(cfg, _task(cfg), model=model, strategy="retry", max_rounds=3)
    assert outcome.success, outcome
    assert outcome.strategy == "retry" and outcome.rounds == 2
    assert outcome.public_ok and outcome.hidden_ok


def test_retry_gives_up_at_max_rounds(tmp_path):
    build_task(tmp_path, "task_001")
    cfg = make_cfg(tmp_path)
    model = MockModel(script(*[{"content": DO_NOTHING}] * 2))
    outcome = run_task(cfg, _task(cfg), model=model, strategy="retry", max_rounds=2)
    assert not outcome.success
    assert outcome.rounds == 2
    assert outcome.steps == 2


def test_verifier_feeds_back_test_failures(tmp_path):
    build_task(tmp_path, "task_001")
    cfg = make_cfg(tmp_path)
    model = MockModel(script({"content": DO_NOTHING}, *FIX_THEN_DONE))
    outcome = run_task(cfg, _task(cfg), model=model, strategy="verifier", max_rounds=2)
    assert outcome.success
    assert outcome.rounds == 2
    second_goal = "\n".join(m.content or "" for m in model.calls[1] if m.role == "user")
    assert "【验证反馈】" in second_goal and "test_add" in second_goal


def test_recovery_rolls_back_regression(tmp_path):
    _build_dual_task(tmp_path)
    cfg = make_cfg(tmp_path)
    model = MockModel(
        script(
            {
                "tool_calls": [
                    {
                        "name": "edit_file",
                        "arguments": {
                            "path": "calc.py",
                            "old_string": "def add(a, b):\n    return a - b",
                            "new_string": "def add(a, b):\n    return a + b",
                        },
                    }
                ]
            },
            {"content": "修好 add"},
            {
                "tool_calls": [
                    {
                        "name": "edit_file",
                        "arguments": {
                            "path": "calc.py",
                            "old_string": "def add(a, b):\n    return a + b",
                            "new_string": "def add(a, b):\n    return a * b",
                        },
                    }
                ]
            },
            {"content": "改坏 add"},
        )
    )
    outcome = run_task(
        cfg,
        _task(cfg, "task_777"),
        model=model,
        strategy="recovery",
        max_rounds=2,
        keep=True,
        run_id="recovery-1",
    )
    assert outcome.rounds == 2 and outcome.rolled_back
    assert not outcome.success  # sub 仍未修
    assert outcome.public_passed == 1  # 回滚后保留 add 的修复
    restored = (tmp_path / "ws" / "recovery-1" / "repo" / "calc.py").read_text(encoding="utf-8")
    assert "def add(a, b):\n    return a + b" in restored
    assert "a * b" not in restored


def test_recovery_keeps_changes_when_passed_ties(tmp_path):
    """通过数持平不算退化：不回滚，保留本轮有效修改。"""
    _build_dual_task(tmp_path)
    cfg = make_cfg(tmp_path)
    model = MockModel(
        script(
            {
                "tool_calls": [
                    {
                        "name": "edit_file",
                        "arguments": {
                            "path": "calc.py",
                            "old_string": "def add(a, b):\n    return a - b",
                            "new_string": "def add(a, b):\n    return a + b",
                        },
                    }
                ]
            },
            {"content": "修好 add"},
            {
                "tool_calls": [
                    {
                        "name": "edit_file",
                        "arguments": {
                            "path": "calc.py",
                            "old_string": "def add(a, b):\n    return a + b",
                            "new_string": "def add(a, b):\n    return a - b",
                        },
                    },
                    {
                        "name": "edit_file",
                        "arguments": {
                            "path": "calc.py",
                            "old_string": "def sub(a, b):\n    return a + b",
                            "new_string": "def sub(a, b):\n    return a - b",
                        },
                    },
                ]
            },
            {"content": "换修 sub"},
        )
    )
    outcome = run_task(
        cfg,
        _task(cfg, "task_777"),
        model=model,
        strategy="recovery",
        max_rounds=2,
        keep=True,
        run_id="recovery-tie",
    )
    assert outcome.rounds == 2
    assert not outcome.rolled_back
    assert outcome.public_passed == 1
    kept = (tmp_path / "ws" / "recovery-tie" / "repo" / "calc.py").read_text(encoding="utf-8")
    assert "def sub(a, b):\n    return a - b" in kept  # 本轮修改保留，未被回滚


def test_unknown_strategy_rejected(tmp_path):
    build_task(tmp_path, "task_001")
    cfg = make_cfg(tmp_path)
    with pytest.raises(ValueError, match="未知策略"):
        run_task(cfg, _task(cfg), model=MockModel([]), strategy="magic")


def test_strategy_config_validated():
    with pytest.raises(Exception):
        Config(runner={"strategy": "nope"})
    assert Config(runner={"strategy": "recovery"}).runner.strategy == "recovery"


def test_total_steps_capped_across_rounds(tmp_path):
    """总步数 = 单轮预算：第二轮只能用第一轮剩下的额度。"""
    build_task(tmp_path, "task_001")
    cfg = make_cfg(tmp_path)
    cfg.agent.max_steps = 4
    model = MockModel(
        script(
            {"tool_calls": [{"name": "search_files", "arguments": {"pattern": "def"}}]},
            {"tool_calls": [{"name": "read_file", "arguments": {"path": "calc.py"}}]},
            {"content": "没改"},
            {"tool_calls": [{"name": "search_files", "arguments": {"pattern": "x"}}]},
            {"content": "不会被消费"},
        )
    )
    outcome = run_task(cfg, _task(cfg), model=model, strategy="retry", max_rounds=2)
    assert outcome.rounds == 2
    assert outcome.steps == 4  # 第一轮 3 步 + 第二轮只剩 1 步额度


def test_no_progress_early_stop(tmp_path):
    """连续两轮公开测试结果完全相同 → 提前终止，不再烧第三轮。"""
    build_task(tmp_path, "task_001")
    cfg = make_cfg(tmp_path)
    model = MockModel(script({"content": "不动"}, {"content": "还是不动"}))
    outcome = run_task(cfg, _task(cfg), model=model, strategy="verifier", max_rounds=3)
    assert outcome.rounds == 2
    assert not outcome.success


class _TokenBurner:
    """每次回复固定耗 200 Token，用来把单轮预算烧穿。"""

    def chat(self, messages, tools=None, max_retries=0):
        from vare.agent.schemas import Message, ModelResponse, Usage

        return ModelResponse(
            message=Message(role="assistant", content="不动"),
            usage=Usage(prompt_tokens=100, completion_tokens=100, total_tokens=200),
        )

    def close(self):
        pass


def test_budget_overdraft_stops_instead_of_crashing(tmp_path):
    """单轮就把预算烧穿时，下一轮额度为负 → 夹到 0 并停止，不抛异常。"""
    build_task(tmp_path, "task_001")
    cfg = make_cfg(tmp_path)
    cfg.agent.token_budget = 100
    outcome = run_task(cfg, _task(cfg), model=_TokenBurner(), strategy="verifier", max_rounds=3)
    assert outcome.rounds == 1
    assert not outcome.success


class SlowVerifier:
    """每次公开验证固定耗时 0.2s，用于验证耗时入账。"""

    def run_public(self, repo):
        from vare.runner.verifier import TestSummary, VerificationResult

        time.sleep(0.2)
        return VerificationResult(
            ok=False,
            exit_code=1,
            summary=TestSummary(failed=1, failed_tests=["test_add"]),
            output="FAILED test_add",
        )


def test_verification_time_counted(tmp_path):
    build_task(tmp_path, "task_001")
    cfg = make_cfg(tmp_path)
    task = _task(cfg)
    sandbox = Sandbox.create(cfg.resolve(cfg.runner.workdir_root), "task_001", task.repo_dir, run_id="vtime-1")
    try:
        workspace = Workspace.from_config(cfg, sandbox.repo)
        model = MockModel(script({"content": "不动"}, {"content": "不动"}))
        result = execute(
            cfg, task, sandbox, SlowVerifier(), model, workspace,
            strategy="verifier", max_rounds=2,
        )
        # 两次验证各 0.2s 必须计入总消耗（AgentLoop 自身耗时另计）
        assert result.wall_clock_s >= 0.4
        assert result.rounds == 2
    finally:
        sandbox.cleanup()


def test_repeat_reports_median_and_spread(tmp_path):
    build_task(tmp_path, "task_001")
    cfg = make_cfg(tmp_path)
    report = run_suite(
        cfg,
        model_factory=lambda: MockModel(script(*FIX_THEN_DONE)),
        strategy="direct",
        repeat=3,
    )
    assert len(report.outcomes) == 3
    assert report.repeat == 3 and report.strategy == "direct"
    assert len(report.per_task) == 1
    item = report.per_task[0]
    assert item.runs == 3 and item.success_count == 3
    assert report.metrics["run_count"] == 3 and report.metrics["task_count"] == 1
    assert report.metrics["success_rate_median"] == 1.0
    assert report.metrics["success_rate_std"] == 0.0

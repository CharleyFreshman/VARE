import json

import pytest

from vare.agent.loop import AgentLoop, Budget, bundle_to_messages, load_mock_script
from vare.agent.model import MockModel
from vare.agent.schemas import Message, ModelResponse, ToolCall, Usage
from vare.agent.tools import Workspace
from vare.config import Config
from vare.trace import read_trajectory

FIX = ["-q", "-p", "no:cacheprovider"]


class StubModel:
    """可控 usage 的假模型，用于预算类终止条件。"""

    def __init__(self, responses):
        self.items = list(responses)

    def chat(self, messages, tools=None, max_retries=0):
        return self.items.pop(0)


@pytest.fixture
def ws(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    (root / "calc.py").write_text("def add(a, b):\n    return a - b\n", encoding="utf-8")
    (root / "test_calc.py").write_text(
        "from calc import add\n\n\ndef test_add():\n    assert add(1, 2) == 3\n", encoding="utf-8"
    )
    return Workspace(root=root, pytest_args=FIX)


def make_loop(cfg, model, ws, tmp_path, system_prompt=None):
    kwargs = {"log_dir": tmp_path / "logs"}
    if system_prompt:
        kwargs["system_prompt"] = system_prompt
    return AgentLoop(cfg, model, ws, **kwargs)


def test_single_turn_completion(cfg_factory, ws, tmp_path):
    loop = make_loop(cfg_factory(), MockModel(["已完成检查"]), ws, tmp_path)
    result = loop.run("看一下 calc.py")
    assert result.stop_reason == "completed" and result.completed
    assert result.steps == 1 and result.final_content == "已完成检查"
    run_dir = tmp_path / "logs" / result.run_id
    assert (run_dir / "result.json").exists()
    snapshot = json.loads((run_dir / "config.json").read_text(encoding="utf-8"))
    assert snapshot["run_id"] == result.run_id
    assert snapshot["config"]["agent"]["max_steps"] == 6
    kinds = [r["type"] for r in read_trajectory(run_dir / "trajectory.jsonl")]
    assert kinds == ["run_start", "assistant", "run_end"]


def test_multi_step_bug_fix(cfg_factory, ws, tmp_path):
    script = bundle_to_messages(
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
    loop = make_loop(cfg_factory(), MockModel(script), ws, tmp_path)
    result = loop.run("修复 add 的错误实现")
    assert result.completed and result.steps == 5
    assert result.tool_calls == 4 and result.invalid_tool_calls == 0
    assert "return a + b" in (ws.root / "calc.py").read_text(encoding="utf-8")
    records = list(read_trajectory(tmp_path / "logs" / result.run_id / "trajectory.jsonl"))
    tools = [r for r in records if r["type"] == "tool"]
    assert [t["name"] for t in tools] == ["search_files", "read_file", "edit_file", "run_tests"]
    assert tools[-1]["observation"].startswith("exit_code=0")


def test_max_steps_stop(cfg_factory, ws, tmp_path):
    cfg = cfg_factory()
    cfg.agent.max_steps = 2
    script = bundle_to_messages(
        [{"tool_calls": [{"name": "search_files", "arguments": {"pattern": "x"}}]}] * 3
    )
    result = make_loop(cfg, MockModel(script), ws, tmp_path).run("死循环")
    assert result.stop_reason == "max_steps" and not result.completed
    assert result.steps == 2


def test_token_budget_stop(cfg_factory, ws, tmp_path):
    cfg = cfg_factory()
    cfg.agent.token_budget = 5
    resp = ModelResponse(
        message=Message(
            role="assistant",
            content="继续查",
            tool_calls=[ToolCall(id="c1", name="search_files", arguments={"pattern": "add"})],
        ),
        usage=Usage(prompt_tokens=10, completion_tokens=5, total_tokens=15),
    )
    result = make_loop(cfg, StubModel([resp, resp]), ws, tmp_path).run("预算测试")
    assert result.stop_reason == "token_budget" and result.steps == 1


def test_cost_budget_stop(cfg_factory, ws, tmp_path):
    cfg = cfg_factory()
    cfg.model.prompt_usd_per_1m = 1_000_000
    cfg.agent.cost_budget_usd = 0.5
    resp = ModelResponse(
        message=Message(
            role="assistant",
            content="继续查",
            tool_calls=[ToolCall(id="c1", name="search_files", arguments={"pattern": "add"})],
        ),
        usage=Usage(prompt_tokens=10, completion_tokens=0, total_tokens=10),
    )
    result = make_loop(cfg, StubModel([resp, resp]), ws, tmp_path).run("成本测试")
    assert result.stop_reason == "cost_budget"
    assert result.cost_usd > 0.5


def test_wall_clock_stop(cfg_factory, ws, tmp_path, monkeypatch):
    cfg = cfg_factory()
    cfg.agent.wall_clock_s = 10
    ticks = iter([0.0, 100.0, 200.0, 200.0])
    monkeypatch.setattr("vare.agent.loop.time.monotonic", lambda: next(ticks))
    result = make_loop(cfg, MockModel(["不该被调用"]), ws, tmp_path).run("超时测试")
    assert result.stop_reason == "wall_clock" and result.steps == 0


def test_model_error_is_contained(cfg_factory, ws, tmp_path):
    result = make_loop(cfg_factory(), MockModel([]), ws, tmp_path).run("空脚本")
    assert result.stop_reason == "model_error" and not result.completed
    assert "脚本已耗尽" in (result.error or "")


def test_invalid_tool_and_bad_arguments_counted(cfg_factory, ws, tmp_path):
    script = bundle_to_messages(
        [
            {"tool_calls": [{"name": "rm_rf", "arguments": {}}]},
            {"tool_calls": [{"name": "read_file", "arguments": {"start_line": 0}}]},
            {"content": "放弃了"},
        ]
    )
    result = make_loop(cfg_factory(), MockModel(script), ws, tmp_path).run("非法工具")
    assert result.completed and result.invalid_tool_calls == 2
    records = list(read_trajectory(tmp_path / "logs" / result.run_id / "trajectory.jsonl"))
    observations = [r["observation"] for r in records if r["type"] == "tool"]
    assert observations[0].startswith("ERROR: 未知工具")
    assert observations[1].startswith("ERROR: 参数非法")


def test_budget_caps_tokens_across_rounds(cfg_factory, ws, tmp_path):
    resp = ModelResponse(
        message=Message(
            role="assistant",
            content="继续查",
            tool_calls=[ToolCall(id="c1", name="search_files", arguments={"pattern": "a"})],
        ),
        usage=Usage(prompt_tokens=8, completion_tokens=4, total_tokens=12),
    )
    budget = Budget(tokens_left=10, steps_left=3, wall_s_left=60.0, cost_left=1.0)
    result = make_loop(cfg_factory(), StubModel([resp, resp]), ws, tmp_path).run("预算封顶", budget=budget)
    assert result.stop_reason == "token_budget" and result.steps == 1
    assert result.usage.total_tokens == 12  # 第 2 步前 12 >= 10 触发封顶


def test_budget_caps_steps(cfg_factory, ws, tmp_path):
    script = bundle_to_messages(
        [{"tool_calls": [{"name": "search_files", "arguments": {"pattern": "x"}}]}] * 5
    )
    budget = Budget(steps_left=2)
    result = make_loop(cfg_factory(), MockModel(script), ws, tmp_path).run("步数封顶", budget=budget)
    assert result.stop_reason == "max_steps" and result.steps == 2


def test_response_id_recorded_in_trace(cfg_factory, ws, tmp_path):
    resp = ModelResponse(
        message=Message(role="assistant", content="完成"),
        response_id="resp-abc-123",
    )
    result = make_loop(cfg_factory(), StubModel([resp]), ws, tmp_path).run("记录ID")
    records = list(read_trajectory(tmp_path / "logs" / result.run_id / "trajectory.jsonl"))
    assistant = next(r for r in records if r["type"] == "assistant")
    assert assistant["model_response_id"] == "resp-abc-123"


def test_empty_reply_not_completed(cfg_factory, ws, tmp_path):
    result = make_loop(cfg_factory(), MockModel(["", "现在给出结论"]), ws, tmp_path).run("空回复")
    assert result.completed and result.steps == 2
    assert result.final_content == "现在给出结论"
    records = list(read_trajectory(tmp_path / "logs" / result.run_id / "trajectory.jsonl"))
    assert [r["type"] for r in records].count("empty_response") == 1


def test_empty_reply_repeats_until_max_steps(cfg_factory, ws, tmp_path):
    cfg = cfg_factory()
    cfg.agent.max_steps = 2
    result = make_loop(cfg, MockModel(["", ""]), ws, tmp_path).run("连续空回复")
    assert result.stop_reason == "max_steps" and not result.completed
    assert result.steps == 2


def test_goal_and_system_prompt_reach_model(cfg_factory, ws, tmp_path):
    model = MockModel(["ok"])
    make_loop(cfg_factory(), model, ws, tmp_path, system_prompt="SYS-X").run("目标-Y")
    first = model.calls[0]
    assert first[0].role == "system" and first[0].content == "SYS-X"
    assert first[1].role == "user" and first[1].content == "目标-Y"


def test_mock_script_roundtrip_from_file(tmp_path):
    path = tmp_path / "s.json"
    path.write_text(
        json.dumps([{"content": "a"}, {"tool_calls": [{"name": "run_tests", "arguments": {}}]}]),
        encoding="utf-8",
    )
    model = load_mock_script(path)
    assert model.chat([]).message.content == "a"
    assert model.chat([]).message.tool_calls[0].name == "run_tests"


def test_mock_script_must_be_list(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="JSON 数组"):
        load_mock_script(path)

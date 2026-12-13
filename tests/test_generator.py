import json

import pytest

from vare.agent.model import ModelError
from vare.agent.schemas import Message, ModelResponse
from vare.config import Config
from vare.generator import build_task, extract_spec, generate_tasks, inject_bug
from vare.runner.task import Task
from vare.runner.verifier import Verifier

SPEC = {
    "title": "修复 add 的符号错误",
    "description": "add 返回了减法结果，请修复后使公开测试通过",
    "difficulty": "easy",
    "tags": ["bugfix"],
    "files": {
        "impl.py": "def add(a, b):\n    return a - b\n",
        "test_impl.py": "from impl import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n",
    },
    "hidden_tests": {
        "test_hidden.py": "from impl import add\n\n\ndef test_negative():\n    assert add(-1, -2) == -3\n"
    },
    "solution": {"impl.py": "def add(a, b):\n    return a + b\n"},
}


def test_extract_spec_accepts_fenced_json():
    text = "```json\n" + json.dumps(SPEC, ensure_ascii=False) + "\n```"
    spec = extract_spec(text)
    assert spec["title"] == SPEC["title"]
    assert spec["difficulty"] == "easy"


def test_extract_spec_rejects_missing_fields():
    with pytest.raises(ValueError, match="缺少字段"):
        extract_spec('{"title": "x"}')


def test_extract_spec_rejects_solution_outside_files():
    bad = dict(SPEC, solution={"other.py": "x = 1\n"})
    with pytest.raises(ValueError, match="solution"):
        extract_spec(json.dumps(bad))


def test_build_task_writes_loadable_layout(tmp_path):
    task_dir = build_task(SPEC, tmp_path / "task_x", "task_x")
    task = Task.load(task_dir)
    assert task.id == "task_x"
    assert (task_dir / "repo" / "test_impl.py").exists()
    assert (task_dir / "hidden_tests" / "test_hidden.py").exists()
    assert (task_dir / "solution" / "impl.py").exists()


def test_inject_bug_derives_failing_repo_from_solution(tmp_path):
    """模型给的初始代码即使能过测试，也要用参考解变异构造出会失败的初始仓库。"""
    spec = dict(
        SPEC,
        files={"impl.py": "def add(a, b):\n    return a + b\n", "test_impl.py": SPEC["files"]["test_impl.py"]},
    )
    task_dir = build_task(spec, tmp_path / "task_bug", "task_bug")
    verifier = Verifier(Config())
    assert verifier.run_public(task_dir / "repo").ok  # 模型给的初始代码其实是对的

    assert inject_bug(task_dir, verifier) is True
    assert verifier.run_public(task_dir / "repo").ok is False
    # 变异只动实现文件，参考解仍是正确版本
    assert "+" in (task_dir / "solution" / "impl.py").read_text(encoding="utf-8")


def test_inject_bug_returns_false_when_public_tests_are_too_weak(tmp_path):
    spec = dict(
        SPEC,
        files={"impl.py": "x = 1\n", "test_impl.py": "def test_nothing():\n    assert True\n"},
    )
    task_dir = build_task(spec, tmp_path / "task_weak", "task_weak")
    assert inject_bug(task_dir, Verifier(Config())) is False
    assert Verifier(Config()).run_public(task_dir / "repo").ok


class ScriptedModel:
    """按顺序返回不同规格，用于验证失败重试与失败目录清理。"""

    def __init__(self, specs: list[dict]) -> None:
        self.specs = specs
        self.calls = 0

    def chat(self, messages, tools=None, max_retries=3):
        spec = self.specs[min(self.calls, len(self.specs) - 1)]
        self.calls += 1
        return ModelResponse(
            message=Message(role="assistant", content=json.dumps(spec, ensure_ascii=False))
        )


def test_failed_attempts_move_out_of_tasks_dir(tmp_path):
    weak = dict(SPEC, files={"impl.py": "x = 1\n", "test_impl.py": "def test_nothing():\n    assert True\n"})
    model = ScriptedModel([weak, SPEC])
    result = generate_tasks(Config(), tmp_path, count=1, attempts=2, model=model)
    assert len(result["accepted"]) == 1
    assert len(result["rejected"]) == 1
    assert model.calls == 2
    assert len(list((tmp_path / "tasks").iterdir())) == 1
    assert len(list((tmp_path / "_rejected").iterdir())) == 1


def test_model_error_does_not_abort_batch(tmp_path):
    class FlakyModel(ScriptedModel):
        def chat(self, messages, tools=None, max_retries=3):
            if self.calls == 0:
                self.calls += 1
                raise ModelError("网络错误: getaddrinfo failed")
            return super().chat(messages)

    model = FlakyModel([SPEC])
    result = generate_tasks(Config(), tmp_path, count=1, attempts=2, model=model)
    assert len(result["accepted"]) == 1
    assert len(result["rejected"]) == 1
    assert "模型调用失败" in result["rejected"][0]["reason"]


def test_duplicate_of_existing_task_is_rejected(tmp_path):
    """跨批次生成同一道题时要被查重拦下，而不是留在 tasks/ 里。"""
    generate_tasks(Config(), tmp_path, count=1, attempts=1, model=ScriptedModel([SPEC]))
    result = generate_tasks(Config(), tmp_path, count=1, attempts=1, model=ScriptedModel([SPEC]))
    assert result["accepted"] == []
    assert "重复" in result["rejected"][0]["reason"]
    assert len(list((tmp_path / "tasks").iterdir())) == 1


class FakeModel:
    def __init__(self, spec: dict) -> None:
        self.spec = spec
        self.calls = 0
        self.prompts: list[str] = []

    def chat(self, messages, tools=None, max_retries=3):
        self.calls += 1
        self.prompts.append(messages[-1].content)
        return ModelResponse(message=Message(role="assistant", content=json.dumps(self.spec, ensure_ascii=False)))


def test_difficulty_flag_reaches_prompt(tmp_path):
    """--difficulty easy 必须写进出题提示；auto 保留 medium/hard 混合。"""
    easy = FakeModel(SPEC)
    generate_tasks(Config(), tmp_path / "easy", count=1, attempts=1, model=easy, difficulty="easy")
    assert "难度：easy" in easy.prompts[0]
    auto = FakeModel(SPEC)
    generate_tasks(Config(), tmp_path / "auto", count=1, attempts=1, model=auto)
    assert "难度：medium" in auto.prompts[0]


def test_generate_tasks_accepts_valid_spec(tmp_path):
    model = FakeModel(SPEC)
    result = generate_tasks(Config(), tmp_path, count=1, attempts=1, model=model)
    assert result["accepted"], result
    assert model.calls == 1
    task_dir = tmp_path / "tasks" / result["accepted"][0]
    meta = json.loads((task_dir / "task.json").read_text(encoding="utf-8"))
    assert "AI 生成" in meta["source"]

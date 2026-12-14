import json
import subprocess
import sys

from vare.agent.model import MockModel
from vare.config import Config
from vare.eval.step import run
from vare.train.grpo import score_code

TASK = {"id": "step_t1", "title": "sum", "description": "少加上界", "difficulty": "easy", "tags": ["x"]}


def _make(tmp_path):
    task_dir = tmp_path / "tasks" / "step_t1"
    repo = task_dir / "repo"
    repo.mkdir(parents=True)
    (repo / "impl.py").write_text("def f(n):\n    return sum(range(1, n))\n", encoding="utf-8")
    (repo / "test_impl.py").write_text(
        "from impl import f\n\n\ndef test_f():\n    assert f(3) == 6\n", encoding="utf-8"
    )
    (task_dir / "task.json").write_text(json.dumps(TASK, ensure_ascii=False), encoding="utf-8")
    return tmp_path


def test_step_eval_reports_pass_rate_with_mock_model(tmp_path):
    root = _make(tmp_path)
    good = "```python\ndef f(n):\n    return sum(range(1, n + 1))\n```"
    bad = "我不会"
    model = MockModel([good, bad])
    summary = run(Config(), root, repeat=2, out_dir=tmp_path / "out", client=model)
    assert summary["tasks"] == 1
    assert summary["runs"] == 2
    assert summary["pass_rate"] == 0.5
    assert summary["code_rate"] == 0.5
    report = json.loads((tmp_path / "out" / "report.json").read_text(encoding="utf-8"))
    assert report["outcomes"][0]["code_found"] is True


def test_score_code_uses_current_interpreter(monkeypatch):
    seen = {}

    class Proc:
        returncode = 1
        stdout = "1 passed, 1 failed in 0.01s"
        stderr = ""

    def fake_run(argv, **kwargs):
        seen["argv"] = argv
        return Proc()

    monkeypatch.setattr(subprocess, "run", fake_run)
    score = score_code({"impl.py": "x = 1\n"}, ["test_impl.py"], "impl.py", "x = 1\n")
    assert seen["argv"][0] == sys.executable
    assert score == 0.525


def test_score_code_runs_real_tests():
    files = {
        "impl.py": "def f(x):\n    return x - 1\n",
        "test_impl.py": "from impl import f\n\n\ndef test_f():\n    assert f(2) == 3\n",
    }
    diag = {}
    assert score_code(files, ["test_impl.py"], "impl.py", "def f(x):\n    return x + 1\n", diag=diag) == 1.0
    assert diag["passed"] == 1
    # 测试真的跑起来但全挂：保留 0.05 保底（GRPO 需要组内方差）
    assert score_code(files, ["test_impl.py"], "impl.py", "def f(x):\n    return x - 1\n") == 0.05


def test_score_code_without_pytest_output_returns_zero(monkeypatch):
    class Proc:
        returncode = 4
        stdout = ""
        stderr = "/usr/bin/python: No module named pytest"

    monkeypatch.setattr(subprocess, "run", lambda *a, **k: Proc())
    assert score_code({"impl.py": "x = 1\n"}, ["test_impl.py"], "impl.py", "x = 1\n") == 0.0


def test_holdout_set_is_disjoint_from_train_set():
    import importlib.util
    from pathlib import Path

    spec = importlib.util.spec_from_file_location(
        "make_step_set", Path(__file__).resolve().parents[1] / "scripts" / "make_step_set.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    train = {row[0] for row in mod.TASKS}
    holdout = {row[0] for row in mod.HOLDOUT_TASKS}
    assert len(train) == len(mod.TASKS) == 14
    assert len(holdout) == len(mod.HOLDOUT_TASKS) == 14
    assert train.isdisjoint(holdout)

import json

from vare.agent.model import MockModel
from vare.config import Config
from vare.eval.step import run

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

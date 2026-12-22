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


def _load_generator():
    import importlib.util
    from pathlib import Path

    spec = importlib.util.spec_from_file_location(
        "make_step_set", Path(__file__).resolve().parents[1] / "scripts" / "make_step_set.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_step_sets_have_disjoint_function_names():
    mod = _load_generator()
    sets = {
        "train": [row[0] for row in mod.TASKS],
        "holdout": [row[0] for row in mod.HOLDOUT_TASKS],
        "holdout_same": [row[0] for row in mod.SAME_TASKS],
        "legacy": [row[0] for row in mod.LEGACY_TASKS],
    }
    assert {name: len(items) for name, items in sets.items()} == {
        "train": 15,
        "holdout": 14,
        "holdout_same": 5,
        "legacy": 7,
    }
    names = list(sets)
    for i, left in enumerate(names):
        for right in names[i + 1:]:
            assert set(sets[left]).isdisjoint(sets[right]), f"{left} 与 {right} 函数名重叠"


def test_train_set_covers_every_family_with_three_levels():
    """P2-16 方向 2：每族 3 题、D1/D2/D3 各一，同族留出集覆盖全部族。"""
    mod = _load_generator()
    by_family: dict[str, list[str]] = {}
    for _name, family, level, *_rest in mod.TASKS:
        by_family.setdefault(family, []).append(level)
    assert len(by_family) == 5, f"族数应为 5，实际 {sorted(by_family)}"
    for family, levels in by_family.items():
        assert sorted(levels) == ["D1", "D2", "D3"], f"{family} 档位分布不对: {levels}"
    assert {row[1] for row in mod.SAME_TASKS} == set(by_family), "同族留出集未覆盖全部族"


def test_score_code_sparse_mode_only_full_pass():
    """奖励消融：sparse 模式下只有断言全过才拿 1.0，部分通过一律 0。"""
    files = {
        "impl.py": "def f(x):\n    return x - 1\n",
        "test_impl.py": "from impl import f\n\n\ndef test_f():\n    assert f(2) == 3\n",
    }
    good = "def f(x):\n    return x + 1\n"
    bad = "def f(x):\n    return x - 1\n"
    assert score_code(files, ["test_impl.py"], "impl.py", good, mode="sparse") == 1.0
    assert score_code(files, ["test_impl.py"], "impl.py", bad, mode="sparse") == 0.0
    # dense 模式保持原行为（0.05 保底）
    assert score_code(files, ["test_impl.py"], "impl.py", bad, mode="dense") == 0.05


def test_summarize_rewards_records_mode():
    """summary 必须回填 reward_mode，否则训练结束后写 meta 会崩（实测 exit=1）。"""
    from vare.train.grpo import summarize_rewards

    records = [
        {"code": True, "reward": 1.0},
        {"code": True, "reward": 0.0},
    ]
    stats = summarize_rewards(records, "sparse")
    assert stats["reward_mode"] == "sparse"
    assert stats["reward_dist"] == {"1.0": 1, "0.0": 1}


def test_six_contract_tasks_have_explicit_contract():
    """6 道曾恒错的题必须在题面里写明输入/输出/边界契约，不能只描述缺陷位置。"""
    mod = _load_generator()
    descs = {row[0]: row[3] for row in mod.TASKS + mod.HOLDOUT_TASKS + mod.LEGACY_TASKS + mod.SAME_TASKS}
    required = {
        "first_index": ("0-based", "返回 1"),
        "normalize_space": ("单个空格", "首尾空白", "'a b'"),
        "parse_bool": ("忽略大小写", "'1'", "'yes'", "False"),
        "safe_div": ("0.0", "不抛异常"),
        "percent_change": ("old", "分母", "10.0"),
        "reverse_words": ("按空格", "词内", "'c b a'"),
    }
    for name, tokens in required.items():
        for token in tokens:
            assert token in descs[name], f"{name} 题面缺契约标记 {token!r}: {descs[name]}"

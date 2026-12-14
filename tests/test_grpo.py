import json

from vare.train.grpo import (
    build_rows,
    clamp_batching,
    extract_code,
    load_step_tasks,
    make_reward,
    score_code,
)

TASK = {
    "id": "gen_t1",
    "title": "求和上界",
    "description": "sum_upto 少加了 n，请修复",
    "difficulty": "easy",
    "tags": ["bugfix"],
}


def _make_task(tmp_path, bad="def sum_upto(n):\n    return sum(range(1, n))\n"):
    task_dir = tmp_path / "tasks" / "gen_t1"
    repo = task_dir / "repo"
    repo.mkdir(parents=True)
    (repo / "impl.py").write_text(bad, encoding="utf-8")
    (repo / "test_impl.py").write_text(
        "from impl import sum_upto\n\n\ndef test_three():\n    assert sum_upto(3) == 6\n",
        encoding="utf-8",
    )
    (task_dir / "task.json").write_text(json.dumps(TASK, ensure_ascii=False), encoding="utf-8")
    return task_dir


def test_summarize_rewards_counts_distribution():
    from vare.train.grpo import summarize_rewards

    rows = [
        {"task_id": "a", "code": True, "compiles": True, "reward": 1.0, "chars": 10},
        {"task_id": "a", "code": True, "compiles": True, "reward": 0.05, "chars": 10},
        {"task_id": "b", "code": False, "compiles": False, "reward": 0.0, "chars": 5},
    ]
    stats = summarize_rewards(rows)
    assert stats["completions"] == 3
    assert stats["code_rate"] == 0.6667
    assert stats["test_pass_rate"] == 0.3333
    assert stats["reward_dist"]["0.05"] == 1


def test_clamp_batching_never_exceeds_rows():
    """数据集 2 行、batch 8 时 TRL 会 0 步训练，必须夹到 2×2。"""
    assert clamp_batching(2, 8, 8) == (2, 2)
    assert clamp_batching(41, 8, 8) == (8, 8)
    assert clamp_batching(41, 6, 4) == (4, 4)


def test_extract_code_handles_fence_and_raw():
    assert extract_code("说明\n```python\ndef f():\n    pass\n```\n") == "def f():\n    pass\n"
    assert extract_code("def g():\n    return 1") == "def g():\n    return 1"
    assert extract_code("我不会") is None


def test_load_step_tasks_finds_impl_and_tests(tmp_path):
    _make_task(tmp_path)
    tasks = load_step_tasks(tmp_path)
    assert len(tasks) == 1
    assert tasks[0].impl_name == "impl.py"
    assert tasks[0].tests == ["test_impl.py"]


def test_score_code_rewards_passing_fix(tmp_path):
    _make_task(tmp_path)
    task = load_step_tasks(tmp_path)[0]
    good = "def sum_upto(n):\n    return sum(range(1, n + 1))\n"
    bad = "def sum_upto(n):\n    return 0\n"
    broken = "def sum_upto(n):\n    return sum(range(1, n + 1)\n"
    assert score_code(task.files, task.tests, task.impl_name, good) == 1.0
    assert score_code(task.files, task.tests, task.impl_name, bad) == 0.05  # 能编译的兜底分
    assert score_code(task.files, task.tests, task.impl_name, broken) == 0.0


def test_reward_function_maps_dataset_columns(tmp_path):
    _make_task(tmp_path)
    task = load_step_tasks(tmp_path)[0]
    rows = build_rows([task])
    reward = make_reward(timeout=60)
    good = "```python\ndef sum_upto(n):\n    return sum(range(1, n + 1))\n```"
    scores = reward(
        [good, "不会写"],
        files=[rows[0]["files"]] * 2,
        tests=[rows[0]["tests"]] * 2,
        impl_name=[rows[0]["impl_name"]] * 2,
    )
    assert scores[0] == 1.0 and scores[1] == 0.0

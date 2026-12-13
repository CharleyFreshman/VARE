import json
from pathlib import Path

from vare.data.dataset import assign_split, index_outcomes, load_samples, write_dataset


def _write_run(
    logs: Path,
    run_id: str,
    task_id: str,
    *,
    goal: str = "把 calc.py 的 add 修好",
    model: str = "test-model",
    tool_calls: int = 1,
    invalid: int = 0,
    stop: str = "completed",
    final: str = "已修好",
    observation: str = "def add(a, b):\n    return a - b",
    tools: tuple[str, ...] = ("read_file",),
    steps: int = 2,
) -> None:
    d = logs / run_id
    d.mkdir(parents=True)
    events: list[dict] = [
        {
            "type": "run_start",
            "run_id": run_id,
            "task_id": task_id,
            "goal": goal,
            "model": model,
        },
    ]
    for index, name in enumerate(tools, start=1):
        events.append(
            {
                "type": "assistant",
                "step": index,
                "content": None,
                "tool_calls": [
                    {
                        "id": f"call_{index}",
                        "name": name,
                        "arguments": {"path": "calc.py"},
                        "raw_arguments": '{"path": "calc.py"}',
                    }
                ],
            }
        )
        events.append(
            {
                "type": "tool",
                "step": index,
                "name": name,
                "arguments": {"path": "calc.py"},
                "observation": observation,
                "ok": True,
            }
        )
    events.append({"type": "assistant", "step": len(tools) + 1, "content": final, "tool_calls": []})
    events.append(
        {
            "type": "run_end",
            "run_id": run_id,
            "task_id": task_id,
            "stop_reason": stop,
            "completed": stop == "completed",
            "steps": steps,
            "tool_calls": tool_calls,
            "invalid_tool_calls": invalid,
            "usage": {"prompt_tokens": 100, "completion_tokens": 34, "total_tokens": 134},
        }
    )
    (d / "trajectory.jsonl").write_text(
        "\n".join(json.dumps(e, ensure_ascii=False) for e in events) + "\n", encoding="utf-8"
    )


def _write_report(experiments: Path, outcomes: list[dict]) -> None:
    d = experiments / "20260101-000000-w3-direct"
    d.mkdir(parents=True)
    (d / "report.json").write_text(
        json.dumps({"outcomes": outcomes}, ensure_ascii=False), encoding="utf-8"
    )


def test_messages_rebuilt_with_tool_call_ids(tmp_path):
    logs = tmp_path / "logs"
    _write_run(logs, "task_001-r1", "task_001")
    _write_report(
        tmp_path / "exp",
        [{"run_id": "task_001-r1", "task_id": "task_001", "success": True,
          "public_ok": True, "hidden_ok": True, "strategy": "direct"}],
    )
    samples, stats = load_samples(logs, tmp_path / "exp")
    assert stats["samples"] == 1
    sample = samples[0]
    assert sample.quality == "success"
    roles = [m["role"] for m in sample.messages]
    assert roles == ["system", "user", "assistant", "tool", "assistant"]
    assert sample.messages[0]["content"].startswith("你是")  # 轨迹未记录时回退默认提示词
    assert sample.messages[2]["tool_calls"][0]["function"]["name"] == "read_file"
    assert sample.messages[3]["tool_call_id"] == "call_1"
    assert sample.messages[3]["content"].startswith("def add")


def test_partial_and_failure_labels(tmp_path):
    logs = tmp_path / "logs"
    _write_run(logs, "task_001-r1", "task_001", final="公开过了")
    _write_run(logs, "task_002-r1", "task_002", final="没修好", observation="别的")
    _write_report(
        tmp_path / "exp",
        [
            {"run_id": "task_001-r1", "task_id": "task_001", "success": False,
             "public_ok": True, "hidden_ok": False, "strategy": "direct"},
            {"run_id": "task_002-r1", "task_id": "task_002", "success": False,
             "public_ok": False, "hidden_ok": False, "strategy": "direct"},
        ],
    )
    samples, _ = load_samples(logs, tmp_path / "exp")
    quality = {s.task_id: s.quality for s in samples}
    assert quality == {"task_001": "partial", "task_002": "failure"}


def test_drops_no_tool_calls_and_harness_error(tmp_path):
    logs = tmp_path / "logs"
    _write_run(logs, "task_001-r1", "task_001", tool_calls=0)
    _write_run(logs, "task_002-r1", "task_002", stop="harness_error")
    _write_run(logs, "task_003-r1", "task_003", tool_calls=3, invalid=3)
    samples, stats = load_samples(logs, None)
    assert samples == []
    assert stats["dropped"] == {"no_tool_calls": 1, "harness_error": 1, "all_invalid_calls": 1}


def test_duplicate_runs_collapse(tmp_path):
    logs = tmp_path / "logs"
    _write_run(logs, "task_001-r1", "task_001")
    _write_run(logs, "task_001-r2", "task_001")
    samples, stats = load_samples(logs, None)
    assert stats["samples"] == 1
    assert stats["dropped"] == {"duplicate": 1}


def test_split_is_by_task_and_deterministic(tmp_path):
    logs = tmp_path / "logs"
    for i in range(12):
        _write_run(logs, f"task_{i:03d}-r1", f"task_{i:03d}", final=f"结论 {i}")
    samples, stats = load_samples(logs, None, seed=7)
    seen: dict[str, str] = {}
    for sample in samples:
        assert seen.setdefault(sample.task_id, sample.split) == sample.split
    again, _ = load_samples(logs, None, seed=7)
    assert [s.split for s in again] == [s.split for s in samples]
    assert sum(stats["split_samples"].values()) == 12
    assert assign_split("task_001", 7) == assign_split("task_001", 7)


def test_max_steps_filter_drops_long_runs(tmp_path):
    logs = tmp_path / "logs"
    _write_run(logs, "task_001-r1", "task_001", steps=8)
    _write_run(logs, "task_002-r1", "task_002", steps=4, final="短轨迹")
    samples, stats = load_samples(logs, None, max_steps=6)
    assert [s.task_id for s in samples] == ["task_002"]
    assert stats["dropped"] == {"too_many_steps": 1}


def test_closed_loop_filter_requires_edit_and_tests(tmp_path):
    logs = tmp_path / "logs"
    _write_run(logs, "task_001-r1", "task_001", tools=("read_file",))
    _write_run(logs, "task_002-r1", "task_002", tools=("read_file", "edit_file", "run_tests"))
    samples, stats = load_samples(logs, None, closed_loop=True)
    assert [s.task_id for s in samples] == ["task_002"]
    assert stats["dropped"] == {"not_closed_loop": 1}


def test_task_prefix_filter_keeps_only_matching_tasks(tmp_path):
    logs = tmp_path / "logs"
    _write_run(logs, "task_001-r1", "task_001")
    _write_run(logs, "gen_100_00_0-r1", "gen_100_00_0", final="生成的题")
    samples, stats = load_samples(logs, None, task_prefix="gen_")
    assert [s.task_id for s in samples] == ["gen_100_00_0"]
    assert stats["dropped"] == {"task_prefix": 1}


def test_write_dataset_outputs(tmp_path):
    logs = tmp_path / "logs"
    _write_run(logs, "task_001-r1", "task_001")
    samples, stats = load_samples(logs, None)
    paths = write_dataset(samples, stats, tmp_path / "data")
    for name in ("all", "train", "val", "test", "stats"):
        assert paths[name].is_file()
    rows = [json.loads(x) for x in paths["all"].read_text(encoding="utf-8").splitlines()]
    assert len(rows) == 1
    assert rows[0]["messages"][0]["role"] == "system"
    assert json.loads(paths["stats"].read_text(encoding="utf-8"))["samples"] == 1


def test_index_outcomes_reads_nested_matrix_reports(tmp_path):
    d = tmp_path / "exp" / "20260101-matrix" / "verifier"
    d.mkdir(parents=True)
    (d / "report.json").write_text(
        json.dumps({"outcomes": [{"run_id": "task_001-r1", "task_id": "task_001", "success": True}]}),
        encoding="utf-8",
    )
    assert index_outcomes(tmp_path / "exp")["task_001-r1"]["success"] is True


def test_index_outcomes_ignores_broken_reports(tmp_path):
    d = tmp_path / "exp" / "bad"
    d.mkdir(parents=True)
    (d / "report.json").write_text("{not json", encoding="utf-8")
    assert index_outcomes(tmp_path / "exp") == {}

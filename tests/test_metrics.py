import json

import pytest

from vare.evaluation.metrics import TaskOutcome, build_report, summarize, write_report


def make_outcome(**kwargs):
    base = dict(task_id="task_001", run_id="r1")
    base.update(kwargs)
    return TaskOutcome(**base)


def test_summary_metrics():
    outcomes = [
        make_outcome(success=True, public_ok=True, hidden_ok=True, tool_calls=4, invalid_tool_calls=0,
                     total_tokens=100, cost_usd=0.002, steps=5, wall_clock_s=10.0),
        make_outcome(task_id="task_002", success=False, public_ok=True, hidden_ok=False,
                     tool_calls=2, invalid_tool_calls=1, total_tokens=300, cost_usd=0.004,
                     steps=3, wall_clock_s=20.0),
    ]
    m = summarize(outcomes)
    assert m["task_count"] == 2 and m["success_count"] == 1
    assert m["success_rate"] == 0.5
    assert m["public_pass_rate"] == 1.0 and m["hidden_pass_rate"] == 0.5
    assert m["invalid_call_rate"] == pytest.approx(1 / 6, abs=1e-6)
    assert m["tool_call_accuracy"] == pytest.approx(5 / 6, abs=1e-6)
    assert m["avg_steps"] == 4.0 and m["avg_tool_calls"] == 3.0
    assert m["total_tokens"] == 400 and m["avg_tokens"] == 200.0
    assert m["total_cost_usd"] == pytest.approx(0.006)
    assert m["success_per_1m_tokens"] == pytest.approx(1 / (400 / 1_000_000))
    assert m["success_per_usd"] == pytest.approx(1 / 0.006, rel=1e-3)


def test_empty_summary_has_no_division_errors():
    m = summarize([])
    assert m["task_count"] == 0 and m["success_rate"] == 0.0
    assert m["invalid_call_rate"] == 0.0 and m["success_per_usd"] == 0.0


def test_report_roundtrip(tmp_path):
    outcome = make_outcome(success=True, public_ok=True, hidden_ok=True)
    report = build_report("w1", "test-model", "t0", "t1", [outcome])
    assert report.metrics["success_rate"] == 1.0
    path = write_report(report, tmp_path / "exp" / "report.json")
    loaded = json.loads(path.read_text(encoding="utf-8"))
    assert loaded["suite"] == "w1"
    assert loaded["outcomes"][0]["task_id"] == "task_001"
    assert loaded["metrics"]["task_count"] == 1

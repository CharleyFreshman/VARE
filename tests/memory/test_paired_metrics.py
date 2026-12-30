"""三臂配对实验的负迁移与重复操作指标测试（纯计算，不发 API 请求）。"""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _module():
    spec = importlib.util.spec_from_file_location(
        "run_memory_paired", ROOT / "scripts" / "run_memory_paired.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _row(success, tokens, wall, repeated=0, hit=True):
    return {
        "success": success,
        "total_tokens": tokens,
        "wall_clock_s": wall,
        "steps": 3,
        "hit": hit,
        "injected_tokens": 50 if hit else 0,
        "repeated_calls": repeated,
        "tool_calls": 4,
    }


def test_compare_counts_wins_losses_negative_transfer_and_costs():
    mod = _module()
    pairs = [
        {"no_memory": _row(True, 1000, 10.0), "raw_episodic": _row(False, 800, 8.0, repeated=2)},
        {"no_memory": _row(False, 900, 9.0), "raw_episodic": _row(False, 700, 7.0, repeated=0)},
        {"no_memory": _row(False, 500, 5.0), "raw_episodic": _row(True, 600, 6.0, repeated=1)},
        {"no_memory": _row(True, 700, 7.0), "raw_episodic": _row(True, 500, 5.0, repeated=3)},
    ]
    cmp = mod._compare(pairs, "raw_episodic")
    assert cmp["n_pairs"] == 4
    assert cmp["wins"] == 1 and cmp["losses"] == 1 and cmp["ties"] == 2
    assert cmp["negative_transfer_rate"] == 0.25
    assert cmp["memory_induced_regression"] == 1
    assert cmp["success_gain"] == 0.0
    assert cmp["avg_delta_tokens"] == (-200 - 200 + 100 - 200) / 4
    assert cmp["avg_delta_repeated_calls"] == (2 + 0 + 1 + 3) / 4


def test_aggregate_reports_repeated_call_rate_and_hit_rate():
    mod = _module()
    rows = [
        _row(True, 100, 2.0, repeated=1, hit=True),
        _row(False, 300, 4.0, repeated=3, hit=False),
    ]
    agg = mod._aggregate(rows)
    assert agg["success_rate"] == 0.5
    assert agg["memory_hit_rate"] == 0.5
    assert agg["avg_repeated_calls"] == 2.0
    assert agg["repeated_call_rate"] == 0.5

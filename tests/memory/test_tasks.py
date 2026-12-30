"""记忆题集清单：构建集/留出集互斥、同族配对、目录结构完整。"""

import json
from pathlib import Path

BENCH = Path(__file__).resolve().parents[2] / "benchmark" / "memory"


def _manifest():
    return json.loads((BENCH / "manifest.json").read_text(encoding="utf-8"))


def test_manifest_splits_are_disjoint_and_family_paired():
    entries = _manifest()["tasks"]
    build = [e for e in entries if e["split"] == "construction"]
    holdout = [e for e in entries if e["split"] == "holdout"]
    assert len(entries) >= 40
    assert len(build) == len(holdout) == 20
    assert {e["id"] for e in build}.isdisjoint({e["id"] for e in holdout})
    assert sorted(e["family"] for e in build) == sorted(e["family"] for e in holdout)
    families = {e["family"] for e in entries}
    assert families == {"contract", "state-machine", "cache", "permissions", "numeric"}
    for family in families:
        assert sum(1 for e in build if e["family"] == family) == 4
        assert sum(1 for e in holdout if e["family"] == family) == 4


def test_task_directories_are_complete():
    for entry in _manifest()["tasks"]:
        task_dir = BENCH / "tasks" / entry["id"]
        assert (task_dir / "task.json").is_file()
        assert list((task_dir / "repo").rglob("test_*.py")), entry["id"]
        assert list((task_dir / "hidden_tests").glob("test_*.py")), entry["id"]
        assert list((task_dir / "solution").rglob("*.py")), entry["id"]

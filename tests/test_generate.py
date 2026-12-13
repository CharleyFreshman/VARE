import json
from pathlib import Path

from vare.config import Config
from vare.generate import code_tokens, duplicate_pairs, mutated_variants, validate_task
from vare.runner.verifier import Verifier

BENCH = Path(__file__).resolve().parent.parent / "benchmark"


def test_mutated_variants_change_code_and_skip_comments():
    source = "# a == b in comment\nif a == b:\n    return 1\n"
    variants = mutated_variants(source, limit=2)
    assert variants
    assert all(v != source for v in variants)
    assert any("a != b" in v for v in variants)


def test_mutated_variants_respect_limit():
    source = "if a == b and c:\n    return a + b\n"
    assert len(mutated_variants(source, limit=1)) == 1


def _fake_task(root: Path, name: str, body: str) -> Path:
    task = root / name
    (task / "repo").mkdir(parents=True)
    (task / "hidden_tests").mkdir()
    (task / "solution").mkdir()
    (task / "repo" / "impl.py").write_text(body, encoding="utf-8")
    (task / "task.json").write_text(
        json.dumps({"id": name, "title": name, "description": "计算函数", "difficulty": "easy", "tags": ["bugfix"]}),
        encoding="utf-8",
    )
    return task


def test_duplicate_pairs_flags_near_identical_tasks(tmp_path):
    left = _fake_task(tmp_path, "task_a", "def add(a, b):\n    return a + b\n")
    right = _fake_task(tmp_path, "task_b", "def add(a, b):\n    return a + b + 0\n")
    other = _fake_task(tmp_path, "task_c", "def normalize(text):\n    return text.strip().lower()\n")
    assert code_tokens(left) == code_tokens(right)
    pairs = duplicate_pairs([left, right, other], threshold=0.8)
    assert ("task_a", "task_b", 1.0) in pairs
    assert all("task_c" not in (x, y) for x, y, _ in pairs)


def test_validate_task_accepts_reference_solution():
    cfg = Config()
    row = validate_task(BENCH / "tasks" / "task_056", Verifier(cfg), max_mutations=0)
    assert row["initial_fail"] is True
    assert row["solution_ok"] is True
    assert row["ok"] is True

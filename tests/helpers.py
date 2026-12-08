"""测试夹具构建：一个可运行的最小任务。"""

import json
from pathlib import Path


def build_task(tmp_path: Path, task_id: str = "task_001", failing: bool = True) -> Path:
    task_dir = tmp_path / "benchmark" / "tasks" / task_id
    repo = task_dir / "repo"
    repo.mkdir(parents=True)
    (task_dir / "task.json").write_text(
        json.dumps(
            {
                "id": task_id,
                "title": "修复 add",
                "description": "add 返回了减法结果，请修复并用测试验证",
                "difficulty": "easy",
                "tags": ["bugfix"],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    expr = "a - b" if failing else "a + b"
    (repo / "calc.py").write_text(f"def add(a, b):\n    return {expr}\n", encoding="utf-8")
    (repo / "test_calc.py").write_text(
        "from calc import add\n\n\ndef test_add():\n    assert add(1, 2) == 3\n", encoding="utf-8"
    )
    hidden = task_dir / "hidden_tests"
    hidden.mkdir()
    (hidden / "test_hidden_add.py").write_text(
        "from calc import add\n\n\ndef test_add_negative():\n    assert add(-1, -2) == -3\n",
        encoding="utf-8",
    )
    return task_dir

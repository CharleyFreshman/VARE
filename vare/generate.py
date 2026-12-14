"""P2-10：任务校验与去重（生成侧见 vare/generator.py）。

三类检查：
1. 初始仓库跑公开测试必须失败（否则任务无意义）；
2. 覆盖 `solution/` 后公开 + 隐藏测试必须全过（参考解成立）；
3. 对参考解做单点变异，隐藏测试必须至少杀死一个（测试有区分力）。
"""

from __future__ import annotations

import hashlib
import re
import shutil
import tempfile
from pathlib import Path
from typing import Any

from vare.runner.task import Task
from vare.runner.verifier import Verifier

IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache", ".git")
MUTATION_RULES = [
    ("==", "!="),
    ("!=", "=="),
    ("<=", "<"),
    (">=", ">"),
    (" + ", " - "),
    (" - ", " + "),
    ("True", "False"),
    (" and ", " or "),
]
CODE_TOKEN_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]{2,}")


def mutated_variants(text: str, limit: int = 4) -> list[str]:
    """按规则生成单点变异文本；跳过注释行，避免改动无意义的 docstring。"""
    variants: list[str] = []
    for old, new in MUTATION_RULES:
        for line in text.splitlines():
            stripped = line.lstrip()
            if stripped.startswith("#") or old not in line:
                continue
            variants.append(text.replace(line, line.replace(old, new, 1), 1))
            break
        if len(variants) >= limit:
            break
    return variants


def validate_task(task_dir: Path, verifier: Verifier, max_mutations: int = 4) -> dict[str, Any]:
    task = Task.load(task_dir)
    solution_dir = task.path / "solution"
    solution = {
        p.relative_to(solution_dir).as_posix(): p
        for p in solution_dir.rglob("*")
        if p.is_file()
    }
    report: dict[str, Any] = {
        "task": task.id,
        "initial_fail": False,
        "solution_ok": False,
        "mutations": [],
        "ok": False,
    }
    with tempfile.TemporaryDirectory(prefix="vare-check-") as tmp:
        work = Path(tmp) / "repo"
        shutil.copytree(task.repo_dir, work, ignore=IGNORE)
        report["initial_fail"] = not verifier.run_public(work).ok

        for name, path in solution.items():
            dst = work / name
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, dst)
        public = verifier.run_public(work)
        hidden = verifier.run_hidden(task.hidden_dir, work)
        report["solution_ok"] = public.ok and hidden.ok
        if not report["solution_ok"]:
            report["detail"] = (public.output if not public.ok else hidden.output)[-800:]

        base = Path(tmp) / "base"
        shutil.copytree(work, base, ignore=IGNORE)
        for name in solution:
            if not name.endswith(".py"):
                continue
            source = (base / name).read_text(encoding="utf-8")
            for index, variant in enumerate(mutated_variants(source, max_mutations)):
                shutil.copy2(base / name, work / name)
                (work / name).write_text(variant, encoding="utf-8")
                killed = not verifier.run_hidden(task.hidden_dir, work).ok
                report["mutations"].append({"file": name, "index": index, "killed": killed})

    killed_any = any(item["killed"] for item in report["mutations"]) if report["mutations"] else True
    report["ok"] = report["initial_fail"] and report["solution_ok"] and killed_any
    report["killed"] = sum(1 for item in report["mutations"] if item["killed"])
    report["mutations_total"] = len(report["mutations"])
    return report


def code_tokens(task_dir: Path) -> set[str]:
    """任务实现代码的标识符集合（排除测试与隐藏测试），用于近似去重。"""
    tokens: set[str] = set()
    repo = Path(task_dir) / "repo"
    for path in repo.rglob("*.py"):
        if path.name.startswith("test_"):
            continue
        tokens |= set(CODE_TOKEN_RE.findall(path.read_text(encoding="utf-8", errors="replace")))
    return tokens


def fingerprint(task_dir: Path) -> str:
    task = Task.load(task_dir)
    digest = hashlib.sha256()
    digest.update(task.description.encode())
    for path in sorted(task.repo_dir.glob("*")):
        if path.is_file():
            digest.update(path.name.encode())
            digest.update(path.read_bytes())
    return digest.hexdigest()[:16]


def jaccard(left: set[str], right: set[str]) -> float:
    if not left or not right:
        return 0.0
    return len(left & right) / len(left | right)


def duplicate_pairs(task_dirs: list[Path], threshold: float = 0.8) -> list[tuple[str, str, float]]:
    tokens = {Path(p).name: code_tokens(Path(p)) for p in task_dirs}
    names = sorted(tokens)
    pairs = []
    for i, left in enumerate(names):
        for right in names[i + 1 :]:
            score = jaccard(tokens[left], tokens[right])
            if score >= threshold:
                pairs.append((left, right, round(score, 3)))
    return pairs

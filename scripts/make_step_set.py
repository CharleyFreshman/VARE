"""生成极简单步修复校准集：单行缺陷 + 单个模块 + 少量断言。

用途：检验 GRPO/单步评测的奖励是否有组内方差。若 3B 在这里都拿不到非零奖励，
说明「单步整份重写」这种形态本身就不适合它，而不是题目太难。

用法：python scripts/make_step_set.py [--out benchmark/generated/step]
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from vare.train.grpo import load_step_tasks, score_code

TASKS = [
    ("off_by_one", "sum_upto 少加了上界 n", "def sum_upto(n):\n    return sum(range(1, n))\n",
     "def sum_upto(n):\n    return sum(range(1, n + 1))\n",
     "from impl import sum_upto\n\n\ndef test_three():\n    assert sum_upto(3) == 6\n"),
    ("clamp_upper", "clamp 的上界差一", "def clamp(x, lo, hi):\n    return max(lo, min(x, hi - 1))\n",
     "def clamp(x, lo, hi):\n    return max(lo, min(x, hi))\n",
     "from impl import clamp\n\n\ndef test_bound():\n    assert clamp(10, 0, 10) == 10\n"),
    ("is_even", "奇偶判断取反", "def is_even(x):\n    return x % 2 == 1\n",
     "def is_even(x):\n    return x % 2 == 0\n",
     "from impl import is_even\n\n\ndef test_even():\n    assert is_even(4) is True and is_even(3) is False\n"),
    ("max_or_none", "空列表应返回 None", "def max_or_none(xs):\n    if not xs:\n        return 0\n    return max(xs)\n",
     "def max_or_none(xs):\n    if not xs:\n        return None\n    return max(xs)\n",
     "from impl import max_or_none\n\n\ndef test_empty():\n    assert max_or_none([]) is None\n"),
    ("mean", "均值分母差一", "def mean(xs):\n    return sum(xs) / (len(xs) - 1)\n",
     "def mean(xs):\n    return sum(xs) / len(xs)\n",
     "from impl import mean\n\n\ndef test_mean():\n    assert mean([2, 4]) == 3\n"),
    ("safe_div", "除零未处理", "def safe_div(a, b):\n    return a / b\n",
     "def safe_div(a, b):\n    return a / b if b else 0.0\n",
     "from impl import safe_div\n\n\ndef test_zero():\n    assert safe_div(1, 0) == 0.0\n"),
    ("strip_prefix", "前缀剥离多切一位",
     "def strip_prefix(s, prefix):\n    return s[len(prefix) + 1:]\n",
     "def strip_prefix(s, prefix):\n    return s[len(prefix):]\n",
     "from impl import strip_prefix\n\n\ndef test_strip():\n    assert strip_prefix('ab_rest', 'ab_') == 'rest'\n"),
    ("count_char", "计数少一", "def count_char(s, ch):\n    return s.count(ch) - 1\n",
     "def count_char(s, ch):\n    return s.count(ch)\n",
     "from impl import count_char\n\n\ndef test_count():\n    assert count_char('aab', 'a') == 2\n"),
    ("dict_default", "缺键未取默认值", "def get_or(d, key, default):\n    return d[key]\n",
     "def get_or(d, key, default):\n    return d.get(key, default)\n",
     "from impl import get_or\n\n\ndef test_missing():\n    assert get_or({}, 'k', 7) == 7\n"),
    ("sort_by_len", "排序方向反了", "def sort_by_len(items):\n    return sorted(items, key=len, reverse=True)\n",
     "def sort_by_len(items):\n    return sorted(items, key=len)\n",
     "from impl import sort_by_len\n\n\ndef test_order():\n    assert sort_by_len(['ccc', 'a', 'bb']) == ['a', 'bb', 'ccc']\n"),
    ("normalize_space", "压缩空白写成删除空格",
     "def normalize_space(s):\n    return s.replace(' ', '')\n",
     "def normalize_space(s):\n    return ' '.join(s.split())\n",
     "from impl import normalize_space\n\n\ndef test_space():\n    assert normalize_space('  a  b ') == 'a b'\n"),
    ("first_index", "下标偏移", "def first_index(xs, x):\n    return xs.index(x) + 1\n",
     "def first_index(xs, x):\n    return xs.index(x)\n",
     "from impl import first_index\n\n\ndef test_index():\n    assert first_index(['a', 'b'], 'b') == 1\n"),
    ("chunk_list", "分块漏掉尾部", "def chunk_list(xs, n):\n    return [xs[i:i + n] for i in range(0, len(xs) - n, n)]\n",
     "def chunk_list(xs, n):\n    return [xs[i:i + n] for i in range(0, len(xs), n)]\n",
     "from impl import chunk_list\n\n\ndef test_chunks():\n    assert chunk_list([1, 2, 3], 2) == [[1, 2], [3]]\n"),
    ("parse_bool", "布尔解析只认 true", "def parse_bool(v):\n    return v == 'true'\n",
     "def parse_bool(v):\n    return v.lower() in {'1', 'true', 'yes'}\n",
     "from impl import parse_bool\n\n\ndef test_yes():\n    assert parse_bool('YES') is True\n"),
]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="benchmark/generated/step")
    args = parser.parse_args()
    out = Path(args.out)
    if out.exists():
        for child in out.iterdir():
            if child.is_dir():
                shutil.rmtree(child)
    tasks_dir = out / "tasks"
    for name, desc, buggy, fixed, test in TASKS:
        task_dir = tasks_dir / f"step_{name}"
        repo = task_dir / "repo"
        repo.mkdir(parents=True, exist_ok=True)
        (repo / "impl.py").write_text(buggy, encoding="utf-8")
        (repo / "test_impl.py").write_text(test, encoding="utf-8")
        (task_dir / "task.json").write_text(
            json.dumps(
                {
                    "id": f"step_{name}",
                    "title": name,
                    "description": desc,
                    "difficulty": "easy",
                    "tags": ["single-line"],
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        (task_dir / "solution.py").write_text(fixed, encoding="utf-8")

    bad: list[str] = []
    for task in load_step_tasks(out):
        broken = score_code(task.files, task.tests, task.impl_name, task.files[task.impl_name])
        fixed_code = (tasks_dir / task.task_id / "solution.py").read_text(encoding="utf-8")
        good = score_code(task.files, task.tests, task.impl_name, fixed_code)
        status = "ok" if broken < 1.0 and good == 1.0 else "FAIL"
        if status == "FAIL":
            bad.append(task.task_id)
        print(f"{task.task_id:<24} broken={broken:<5} fixed={good:<5} {status}")
    print(f"tasks={len(TASKS)} failed={len(bad)}")
    return 0 if not bad else 1


if __name__ == "__main__":
    raise SystemExit(main())

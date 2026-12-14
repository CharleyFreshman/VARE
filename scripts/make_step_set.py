"""生成极简单步修复校准集：单行缺陷 + 单个模块 + 少量断言。

用途：检验 GRPO/单步评测的奖励是否有组内方差。若 3B 在这里都拿不到非零奖励，
说明「单步整份重写」这种形态本身就不适合它，而不是题目太难。

两套题按家族隔离：`train` 是 GRPO 训练集，`holdout` 的 14 个函数与模板族与它无交集，
只用于评测，避免 in-sample 结论。

用法：
    python scripts/make_step_set.py                 # 训练集 → benchmark/generated/step
    python scripts/make_step_set.py --set holdout   # 留出集 → benchmark/generated/step_holdout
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

# 留出集：函数名与模板族都与 TASKS 无交集（字符串重排/去重/区间/JSONL/退避/百分比/
# 分组/字节截断/校验/累加/缺失数/单层展平/滑动平均/连字符）
HOLDOUT_TASKS = [
    ("reverse_words", "reverse_words 按字符反转而不是按词反转",
     "def reverse_words(s):\n    return ' '.join(reversed(s))\n",
     "def reverse_words(s):\n    return ' '.join(reversed(s.split()))\n",
     "from impl import reverse_words\n\n\ndef test_words():\n    assert reverse_words('a b c') == 'c b a'\n"),
    ("dedupe", "去重后顺序被打乱",
     "def dedupe(xs):\n    return list(set(xs))\n",
     "def dedupe(xs):\n    seen = set()\n    out = []\n    for x in xs:\n        if x not in seen:\n            seen.add(x)\n            out.append(x)\n    return out\n",
     "from impl import dedupe\n\n\ndef test_order():\n    assert dedupe([3, 1, 3, 2]) == [3, 1, 2]\n"),
    ("merge_intervals", "首尾相接的区间没有合并",
     "def merge_intervals(rs):\n    out = []\n    for s, e in sorted(rs):\n        if out and s < out[-1][1]:\n            out[-1][1] = max(out[-1][1], e)\n        else:\n            out.append([s, e])\n    return [tuple(r) for r in out]\n",
     "def merge_intervals(rs):\n    out = []\n    for s, e in sorted(rs):\n        if out and s <= out[-1][1]:\n            out[-1][1] = max(out[-1][1], e)\n        else:\n            out.append([s, e])\n    return [tuple(r) for r in out]\n",
     "from impl import merge_intervals\n\n\ndef test_touching():\n    assert merge_intervals([(1, 2), (2, 3)]) == [(1, 3)]\n"),
    ("read_jsonl", "空行导致解析崩溃",
     "import json\n\n\ndef read_jsonl(text):\n    return [json.loads(line) for line in text.splitlines()]\n",
     "import json\n\n\ndef read_jsonl(text):\n    return [json.loads(line) for line in text.splitlines() if line.strip()]\n",
     "from impl import read_jsonl\n\n\ndef test_blank():\n    assert read_jsonl('{\"a\": 1}\\n\\n{\"a\": 2}\\n') == [{'a': 1}, {'a': 2}]\n"),
    ("retry_delay", "退避时间按线性增长",
     "def retry_delay(base, attempt):\n    return base * attempt\n",
     "def retry_delay(base, attempt):\n    return base ** attempt\n",
     "from impl import retry_delay\n\n\ndef test_exp():\n    assert retry_delay(2, 3) == 8\n"),
    ("percent_change", "百分比变化用新值做分母",
     "def percent_change(old, new):\n    return (new - old) / new * 100\n",
     "def percent_change(old, new):\n    return (new - old) / old * 100\n",
     "from impl import percent_change\n\n\ndef test_up():\n    assert percent_change(100, 110) == 10.0\n"),
    ("group_by_key", "分组时缺桶直接 KeyError",
     "def group_by_key(pairs):\n    out = {}\n    for k, v in pairs:\n        out[k].append(v)\n    return out\n",
     "def group_by_key(pairs):\n    out = {}\n    for k, v in pairs:\n        out.setdefault(k, []).append(v)\n    return out\n",
     "from impl import group_by_key\n\n\ndef test_group():\n    assert group_by_key([('a', 1), ('a', 2)]) == {'a': [1, 2]}\n"),
    ("truncate_bytes", "按字节截断多字节字符产生乱码",
     "def truncate_bytes(s, n):\n    return s.encode('utf-8')[:n].decode('utf-8')\n",
     "def truncate_bytes(s, n):\n    return s.encode('utf-8')[:n].decode('utf-8', errors='ignore')\n",
     "from impl import truncate_bytes\n\n\ndef test_multibyte():\n    assert truncate_bytes('中文', 4) == '中'\n"),
    ("valid_email", "只检查有没有 @",
     "def valid_email(s):\n    return '@' in s\n",
     "def valid_email(s):\n    name, _, domain = s.partition('@')\n    return bool(name) and '.' in domain and not domain.startswith('.')\n",
     "from impl import valid_email\n\n\ndef test_domain():\n    assert valid_email('a@b.co') is True and valid_email('a@b') is False\n"),
    ("cumsum", "累加和漏掉最后一个元素",
     "def cumsum(xs):\n    return [sum(xs[:i]) for i in range(len(xs))]\n",
     "def cumsum(xs):\n    return [sum(xs[:i + 1]) for i in range(len(xs))]\n",
     "from impl import cumsum\n\n\ndef test_tail():\n    assert cumsum([1, 2, 3]) == [1, 3, 6]\n"),
    ("missing_number", "缺失数计算漏掉上界 n",
     "def missing_number(xs, n):\n    return sum(range(n)) - sum(xs)\n",
     "def missing_number(xs, n):\n    return sum(range(n + 1)) - sum(xs)\n",
     "from impl import missing_number\n\n\ndef test_n():\n    assert missing_number([1, 2, 4], 4) == 3\n"),
    ("flatten_once", "非列表元素被直接 extend 触发 TypeError",
     "def flatten_once(xs):\n    out = []\n    for x in xs:\n        out.extend(x)\n    return out\n",
     "def flatten_once(xs):\n    out = []\n    for x in xs:\n        if isinstance(x, list):\n            out.extend(x)\n        else:\n            out.append(x)\n    return out\n",
     "from impl import flatten_once\n\n\ndef test_one_level():\n    assert flatten_once([[1, [2]], 3]) == [1, [2], 3]\n"),
    ("moving_average", "窗口少取一个元素",
     "def moving_average(xs, n):\n    return [sum(xs[i:i + n - 1]) / (n - 1) for i in range(len(xs) - n + 1)]\n",
     "def moving_average(xs, n):\n    return [sum(xs[i:i + n]) / n for i in range(len(xs) - n + 1)]\n",
     "from impl import moving_average\n\n\ndef test_window():\n    assert moving_average([1, 2, 3], 2) == [1.5, 2.5]\n"),
    ("slugify", "标题连字符未小写",
     "def slugify(title):\n    return '-'.join(title.split())\n",
     "def slugify(title):\n    return '-'.join(title.lower().split())\n",
     "from impl import slugify\n\n\ndef test_case():\n    assert slugify('Hello World') == 'hello-world'\n"),
]

SETS = {"train": (TASKS, "benchmark/generated/step"), "holdout": (HOLDOUT_TASKS, "benchmark/generated/step_holdout")}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--set", choices=sorted(SETS), default="train")
    parser.add_argument("--out", default="")
    args = parser.parse_args()
    tasks, default_out = SETS[args.set]
    out = Path(args.out or default_out)
    if out.exists():
        for child in out.iterdir():
            if child.is_dir():
                shutil.rmtree(child)
    tasks_dir = out / "tasks"
    for name, desc, buggy, fixed, test in tasks:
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
                    "tags": ["single-line", args.set],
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
    print(f"set={args.set} tasks={len(tasks)} failed={len(bad)}")
    return 0 if not bad else 1


if __name__ == "__main__":
    raise SystemExit(main())

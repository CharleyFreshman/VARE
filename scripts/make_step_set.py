"""生成极简单步修复校准集：单文件缺陷 + 少量断言 + 可验证奖励。

用途：检验 GRPO/单步评测的奖励是否有组内方差。若 3B 在这里都拿不到非零奖励，
说明「单步整份重写」这种形态本身就不适合它，而不是题目太难。

四套题（P2-16 方向 2）：
    train        15 题 = 5 族 × 3 档（D1 easy / D2 medium / D3 hard），GRPO 训练集
    holdout      14 题，与 train 跨族，作为「跨族迁移」对照（W3 §5.4 口径）
    holdout_same 5 题，与 train 同族但函数不同，作为「同族迁移」探针
    legacy        7 题，改题前的旧训练题，只留作历史回归，不参与训练与评测

族按「可迁移修复模式」划分而非语义主题：F1 边界差一、F2 空值缺省、
F3 返回契约、F4 文本规范化、F5 聚合结构。难度按「要改几处 + 几条契约」划分：
D1 单行单点、D2 2–3 行 + 1 个边界、D3 ≥3 个语义点。多断言的题会因
`score_code` 的 0.05 + 0.95 × 通过比例产生分层奖励，是 GRPO 需要的组内方差来源。

用法：
    python scripts/make_step_set.py                     # 训练集 → benchmark/generated/step
    python scripts/make_step_set.py --set holdout        # 跨族留出集
    python scripts/make_step_set.py --set holdout_same   # 同族留出集
    python scripts/make_step_set.py --set legacy         # 旧题归档
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from vare.train.grpo import load_step_tasks, score_code

# (name, family, level, description, buggy, fixed, tests)
TASKS = [
    # ---------- F1 边界差一：索引、切片、闭区间上界 ----------
    ("sum_upto", "F1-boundary", "D1", "sum_upto 少加了上界 n",
     "def sum_upto(n):\n    return sum(range(1, n))\n",
     "def sum_upto(n):\n    return sum(range(1, n + 1))\n",
     "from impl import sum_upto\n\n\ndef test_three():\n    assert sum_upto(3) == 6\n"),
    ("clamp", "F1-boundary", "D2",
     "clamp(x, lo, hi) 把值限制在闭区间 [lo, hi]：x 超过 hi 时返回 hi，低于 lo 时返回 lo；"
     "lo > hi 时返回 lo；x 为 None 时返回 None。现在上界少算 1，且没处理 lo > hi。",
     "def clamp(x, lo, hi):\n    if x is None:\n        return None\n    return max(lo, min(x, hi - 1))\n",
     "def clamp(x, lo, hi):\n    if x is None:\n        return None\n    if lo > hi:\n        return lo\n    return max(lo, min(x, hi))\n",
     "from impl import clamp\n\n\ndef test_upper():\n    assert clamp(10, 0, 10) == 10\n\n\n"
     "def test_inverted():\n    assert clamp(5, 9, 1) == 9\n\n\n"
     "def test_none():\n    assert clamp(None, 0, 1) is None\n"),
    ("paginate", "F1-boundary", "D3",
     "paginate(total, page, size) 返回半开区间 (start, stop)：page 从 1 开始，size 为非正时按 1 处理、"
     "上限 100，超出末页返回 (total, total)。现在起点多算一页也没有任何边界处理。",
     "def paginate(total, page, size):\n    start = page * size\n    return start, start + size\n",
     "def paginate(total, page, size):\n    size = min(max(size, 1), 100)\n    page = max(page, 1)\n"
     "    start = min((page - 1) * size, total)\n    return start, min(start + size, total)\n",
     "from impl import paginate\n\n\ndef test_first():\n    assert paginate(25, 1, 10) == (0, 10)\n\n\n"
     "def test_last():\n    assert paginate(25, 3, 10) == (20, 25)\n\n\n"
     "def test_overflow():\n    assert paginate(25, 99, 10) == (25, 25)\n\n\n"
     "def test_size_floor():\n    assert paginate(5, 1, 0) == (0, 1)\n"),
    # ---------- F2 空值缺省：空输入契约、缺键默认、None ----------
    ("max_or_none", "F2-empty", "D1", "max_or_none 空列表应返回 None",
     "def max_or_none(xs):\n    if not xs:\n        return 0\n    return max(xs)\n",
     "def max_or_none(xs):\n    if not xs:\n        return None\n    return max(xs)\n",
     "from impl import max_or_none\n\n\ndef test_empty():\n    assert max_or_none([]) is None\n"),
    ("get_or", "F2-empty", "D2",
     "get_or(d, key, default) 取嵌套值：key 支持 'a.b' 两级路径，任一层缺键或值为 None 时返回 default。"
     "现在缺键直接 KeyError，也不支持路径。",
     "def get_or(d, key, default):\n    return d[key]\n",
     "def get_or(d, key, default):\n    cur = d\n    for part in key.split('.'):\n"
     "        if not isinstance(cur, dict) or part not in cur or cur[part] is None:\n"
     "            return default\n        cur = cur[part]\n    return cur\n",
     "from impl import get_or\n\n\ndef test_missing():\n    assert get_or({}, 'k', 7) == 7\n\n\n"
     "def test_none_value():\n    assert get_or({'k': None}, 'k', 7) == 7\n\n\n"
     "def test_nested():\n    assert get_or({'a': {'b': 1}}, 'a.b', 0) == 1\n"),
    ("summarize", "F2-empty", "D3",
     "summarize(records) 统计形如 {'v': 数字} 的记录：缺 'v' 或 'v' 为 None 按 0 计，其它字段忽略，"
     "空列表返回 {'n': 0, 'sum': 0}。现在缺字段就 KeyError、None 会污染求和。",
     "def summarize(records):\n    total = 0\n    for r in records:\n        total += r['v']\n"
     "    return {'n': len(records), 'sum': total}\n",
     "def summarize(records):\n    total = 0\n    for r in records:\n        v = r.get('v')\n"
     "        total += v if v is not None else 0\n    return {'n': len(records), 'sum': total}\n",
     "from impl import summarize\n\n\ndef test_none_value():\n"
     "    assert summarize([{'v': 1}, {'v': None}]) == {'n': 2, 'sum': 1}\n\n\n"
     "def test_empty():\n    assert summarize([]) == {'n': 0, 'sum': 0}\n\n\n"
     "def test_missing_key():\n    assert summarize([{'x': 1}]) == {'n': 1, 'sum': 0}\n"),
    # ---------- F3 返回契约：非法输入返回而非抛、值域解析 ----------
    ("safe_div", "F3-contract", "D1",
     "safe_div(a, b) 除零未处理：b 为 0 时会抛 ZeroDivisionError。请修复为：b 为 0 时返回 0.0（不抛异常），"
     "b 非 0 时返回 a / b。",
     "def safe_div(a, b):\n    return a / b\n",
     "def safe_div(a, b):\n    return a / b if b else 0.0\n",
     "from impl import safe_div\n\n\ndef test_zero():\n    assert safe_div(1, 0) == 0.0\n"),
    ("parse_bool", "F3-contract", "D2",
     "parse_bool(v) 布尔解析：忽略大小写与前后空白，'1'、'true'、'yes' 返回 True，"
     "'0'、'false'、'no' 及其它输入返回 False。现在只认小写 'true'。",
     "def parse_bool(v):\n    return v == 'true'\n",
     "def parse_bool(v):\n    s = str(v).strip().lower()\n    return s in {'1', 'true', 'yes'}\n",
     "from impl import parse_bool\n\n\ndef test_upper():\n    assert parse_bool('YES') is True\n\n\n"
     "def test_zero():\n    assert parse_bool(' 0 ') is False\n\n\n"
     "def test_no():\n    assert parse_bool('no') is False\n"),
    ("parse_amount", "F3-contract", "D3",
     "parse_amount(s) 解析金额字符串：可带 '$'、千分位逗号、括号表示负数、'%' 只作后缀（数值不除以 100）；"
     "空串、非字符串或无法解析时返回 None，不抛异常。",
     "def parse_amount(s):\n    return float(s)\n",
     "def parse_amount(s):\n    if not isinstance(s, str):\n        return None\n"
     "    t = s.strip().replace('$', '').replace(',', '').replace('%', '')\n"
     "    if not t:\n        return None\n    neg = t.startswith('(') and t.endswith(')')\n"
     "    if neg:\n        t = t[1:-1]\n    try:\n        v = float(t)\n    except ValueError:\n        return None\n"
     "    return -v if neg else v\n",
     "from impl import parse_amount\n\n\ndef test_thousands():\n    assert parse_amount('$1,200.50') == 1200.5\n\n\n"
     "def test_paren_negative():\n    assert parse_amount('(30)') == -30.0\n\n\n"
     "def test_percent_suffix():\n    assert parse_amount('12%') == 12.0\n\n\n"
     "def test_invalid():\n    assert parse_amount('abc') is None\n"),
    # ---------- F4 文本规范化：空白、大小写、多字节、分隔符 ----------
    ("normalize_space", "F4-text", "D1",
     "normalize_space(s) 把压缩空白写成了删除全部空格。请修复为：把连续空白（空格/制表符/换行）压缩为单个空格，"
     "并去掉首尾空白；例如 normalize_space('  a  b ') 返回 'a b'。",
     "def normalize_space(s):\n    return s.replace(' ', '')\n",
     "def normalize_space(s):\n    return ' '.join(s.split())\n",
     "from impl import normalize_space\n\n\ndef test_space():\n    assert normalize_space('  a  b ') == 'a b'\n"),
    ("snake_case", "F4-text", "D2",
     "snake_case(s) 把空格与连字符统一成小写下划线：连续分隔符合并为一个，首尾不留下划线；驼峰不做拆分。"
     "现在只替换了空格，连字符与连续分隔符都没处理。",
     "def snake_case(s):\n    return s.replace(' ', '_').lower()\n",
     "import re\n\n\ndef snake_case(s):\n    t = re.sub(r'[\\s\\-_]+', '_', s)\n    return t.strip('_').lower()\n",
     "from impl import snake_case\n\n\ndef test_space():\n    assert snake_case('Hello World') == 'hello_world'\n\n\n"
     "def test_dash():\n    assert snake_case('a--b  c') == 'a_b_c'\n\n\n"
     "def test_edges():\n    assert snake_case(' _x_ ') == 'x'\n"),
    ("ellipsis_truncate", "F4-text", "D3",
     "ellipsis_truncate(s, max_bytes) 按 UTF-8 字节上限截断：不切断多字节字符，发生截断时追加 '…' 且总字节数"
     "不超过 max_bytes；max_bytes 小于 3 时返回空串；未发生截断时原样返回、不加省略号。",
     "def ellipsis_truncate(s, max_bytes):\n"
     "    return s.encode('utf-8')[:max_bytes].decode('utf-8') + '…'\n",
     "def ellipsis_truncate(s, max_bytes):\n    data = s.encode('utf-8')\n"
     "    if len(data) <= max_bytes:\n        return s\n    if max_bytes < 3:\n        return ''\n"
     "    cut = data[:max_bytes - 3].decode('utf-8', errors='ignore')\n    return cut + '…'\n",
     "from impl import ellipsis_truncate\n\n\ndef test_no_cut():\n"
     "    assert ellipsis_truncate('abcdef', 10) == 'abcdef'\n\n\n"
     "def test_multibyte():\n    assert ellipsis_truncate('abcd中文', 9) == 'abcd…'\n\n\n"
     "def test_too_small():\n    assert ellipsis_truncate('abc', 1) == ''\n"),
    # ---------- F5 聚合结构：累加窗口、保序去重、区间合并 ----------
    ("prefix_sums", "F5-aggregate", "D1", "prefix_sums 漏掉最后一项的累加",
     "def prefix_sums(xs):\n    return [sum(xs[:i]) for i in range(len(xs))]\n",
     "def prefix_sums(xs):\n    return [sum(xs[:i + 1]) for i in range(len(xs))]\n",
     "from impl import prefix_sums\n\n\ndef test_tail():\n    assert prefix_sums([1, 2, 3]) == [1, 3, 6]\n"),
    ("stable_unique", "F5-aggregate", "D2",
     "stable_unique(xs) 去重时保留首次出现的顺序，元素可能是不可哈希的 list/dict，需按相等性比较；"
     "现在直接 set()，顺序会乱且不可哈希元素会抛 TypeError。",
     "def stable_unique(xs):\n    return list(set(xs))\n",
     "def stable_unique(xs):\n    out = []\n    for x in xs:\n        if x not in out:\n            out.append(x)\n    return out\n",
     "from impl import stable_unique\n\n\ndef test_order():\n    assert stable_unique([3, 1, 3, 2]) == [3, 1, 2]\n\n\n"
     "def test_unhashable():\n    assert stable_unique([[1], [1], [2]]) == [[1], [2]]\n"),
    ("merge_ranges", "F5-aggregate", "D3",
     "merge_ranges(ranges) 合并闭区间并统计覆盖点数：重叠或首尾相接（起点 ≤ 上一个终点）合并、终点取最大值，"
     "相邻但不相接（如 (1,2) 与 (3,4)）保持分开；返回 {'merged': [(起点, 终点), ...], 'total': 合并后覆盖的整数个数}，"
     "空输入返回 {'merged': [], 'total': 0}。现在相接区间不合并，total 也算成区间长度之和。",
     "def merge_ranges(ranges):\n    out = []\n    for s, e in sorted(ranges):\n"
     "        if out and s < out[-1][1]:\n            out[-1] = (out[-1][0], max(out[-1][1], e))\n"
     "        else:\n            out.append((s, e))\n"
     "    return {'merged': out, 'total': sum(e - s for s, e in out)}\n",
     "def merge_ranges(ranges):\n    out = []\n    for s, e in sorted(ranges):\n"
     "        if out and s <= out[-1][1]:\n            out[-1] = (out[-1][0], max(out[-1][1], e))\n"
     "        else:\n            out.append((s, e))\n"
     "    return {'merged': out, 'total': sum(e - s + 1 for s, e in out)}\n",
     "from impl import merge_ranges\n\n\ndef test_touching():\n"
     "    assert merge_ranges([(1, 2), (2, 3)]) == {'merged': [(1, 3)], 'total': 3}\n\n\n"
     "def test_contained():\n"
     "    assert merge_ranges([(1, 10), (2, 3)]) == {'merged': [(1, 10)], 'total': 10}\n\n\n"
     "def test_adjacent():\n"
     "    assert merge_ranges([(1, 2), (3, 4)]) == {'merged': [(1, 2), (3, 4)], 'total': 4}\n\n\n"
     "def test_empty():\n    assert merge_ranges([]) == {'merged': [], 'total': 0}\n"),
]

# 跨族留出集：函数名与模板族都与 TASKS 无交集（W3 §5.4 口径），保留不动
HOLDOUT_TASKS = [
    ("reverse_words", "F4-text", "D2",
     "reverse_words(s) 按字符反转而不是按词反转。请修复为：按空格分词后反转词的顺序，词内字符顺序不变；"
     "例如 reverse_words('a b c') 返回 'c b a'。",
     "def reverse_words(s):\n    return ' '.join(reversed(s))\n",
     "def reverse_words(s):\n    return ' '.join(reversed(s.split()))\n",
     "from impl import reverse_words\n\n\ndef test_words():\n    assert reverse_words('a b c') == 'c b a'\n"),
    ("dedupe", "F5-aggregate", "D1", "去重后顺序被打乱",
     "def dedupe(xs):\n    return list(set(xs))\n",
     "def dedupe(xs):\n    seen = set()\n    out = []\n    for x in xs:\n        if x not in seen:\n"
     "            seen.add(x)\n            out.append(x)\n    return out\n",
     "from impl import dedupe\n\n\ndef test_order():\n    assert dedupe([3, 1, 3, 2]) == [3, 1, 2]\n"),
    ("merge_intervals", "F5-aggregate", "D2", "首尾相接的区间没有合并",
     "def merge_intervals(rs):\n    out = []\n    for s, e in sorted(rs):\n"
     "        if out and s < out[-1][1]:\n            out[-1][1] = max(out[-1][1], e)\n"
     "        else:\n            out.append([s, e])\n    return [tuple(r) for r in out]\n",
     "def merge_intervals(rs):\n    out = []\n    for s, e in sorted(rs):\n"
     "        if out and s <= out[-1][1]:\n            out[-1][1] = max(out[-1][1], e)\n"
     "        else:\n            out.append([s, e])\n    return [tuple(r) for r in out]\n",
     "from impl import merge_intervals\n\n\ndef test_touching():\n"
     "    assert merge_intervals([(1, 2), (2, 3)]) == [(1, 3)]\n"),
    ("read_jsonl", "F2-empty", "D2", "空行导致解析崩溃",
     "import json\n\n\ndef read_jsonl(text):\n    return [json.loads(line) for line in text.splitlines()]\n",
     "import json\n\n\ndef read_jsonl(text):\n"
     "    return [json.loads(line) for line in text.splitlines() if line.strip()]\n",
     "from impl import read_jsonl\n\n\ndef test_blank():\n"
     "    assert read_jsonl('{\"a\": 1}\\n\\n{\"a\": 2}\\n') == [{'a': 1}, {'a': 2}]\n"),
    ("retry_delay", "F1-boundary", "D2", "退避时间按线性增长",
     "def retry_delay(base, attempt):\n    return base * attempt\n",
     "def retry_delay(base, attempt):\n    return base ** attempt\n",
     "from impl import retry_delay\n\n\ndef test_exp():\n    assert retry_delay(2, 3) == 8\n"),
    ("percent_change", "F3-contract", "D2",
     "percent_change(old, new) 的百分比变化用新值做了分母。请修复为返回 (new - old) / old * 100"
     "（以旧值 old 为分母）；例如 percent_change(100, 110) 返回 10.0。",
     "def percent_change(old, new):\n    return (new - old) / new * 100\n",
     "def percent_change(old, new):\n    return (new - old) / old * 100\n",
     "from impl import percent_change\n\n\ndef test_up():\n    assert percent_change(100, 110) == 10.0\n"),
    ("group_by_key", "F2-empty", "D2", "分组时缺桶直接 KeyError",
     "def group_by_key(pairs):\n    out = {}\n    for k, v in pairs:\n        out[k].append(v)\n    return out\n",
     "def group_by_key(pairs):\n    out = {}\n    for k, v in pairs:\n"
     "        out.setdefault(k, []).append(v)\n    return out\n",
     "from impl import group_by_key\n\n\ndef test_group():\n"
     "    assert group_by_key([('a', 1), ('a', 2)]) == {'a': [1, 2]}\n"),
    ("truncate_bytes", "F4-text", "D2", "按字节截断多字节字符产生乱码",
     "def truncate_bytes(s, n):\n    return s.encode('utf-8')[:n].decode('utf-8')\n",
     "def truncate_bytes(s, n):\n    return s.encode('utf-8')[:n].decode('utf-8', errors='ignore')\n",
     "from impl import truncate_bytes\n\n\ndef test_multibyte():\n    assert truncate_bytes('中文', 4) == '中'\n"),
    ("valid_email", "F3-contract", "D2", "只检查有没有 @",
     "def valid_email(s):\n    return '@' in s\n",
     "def valid_email(s):\n    name, _, domain = s.partition('@')\n"
     "    return bool(name) and '.' in domain and not domain.startswith('.')\n",
     "from impl import valid_email\n\n\ndef test_domain():\n"
     "    assert valid_email('a@b.co') is True and valid_email('a@b') is False\n"),
    ("cumsum", "F5-aggregate", "D1", "累加和漏掉最后一个元素",
     "def cumsum(xs):\n    return [sum(xs[:i]) for i in range(len(xs))]\n",
     "def cumsum(xs):\n    return [sum(xs[:i + 1]) for i in range(len(xs))]\n",
     "from impl import cumsum\n\n\ndef test_tail():\n    assert cumsum([1, 2, 3]) == [1, 3, 6]\n"),
    ("missing_number", "F1-boundary", "D2", "缺失数计算漏掉上界 n",
     "def missing_number(xs, n):\n    return sum(range(n)) - sum(xs)\n",
     "def missing_number(xs, n):\n    return sum(range(n + 1)) - sum(xs)\n",
     "from impl import missing_number\n\n\ndef test_n():\n    assert missing_number([1, 2, 4], 4) == 3\n"),
    ("flatten_once", "F5-aggregate", "D2", "非列表元素被直接 extend 触发 TypeError",
     "def flatten_once(xs):\n    out = []\n    for x in xs:\n        out.extend(x)\n    return out\n",
     "def flatten_once(xs):\n    out = []\n    for x in xs:\n        if isinstance(x, list):\n"
     "            out.extend(x)\n        else:\n            out.append(x)\n    return out\n",
     "from impl import flatten_once\n\n\ndef test_one_level():\n"
     "    assert flatten_once([[1, [2]], 3]) == [1, [2], 3]\n"),
    ("moving_average", "F5-aggregate", "D2", "窗口少取一个元素",
     "def moving_average(xs, n):\n"
     "    return [sum(xs[i:i + n - 1]) / (n - 1) for i in range(len(xs) - n + 1)]\n",
     "def moving_average(xs, n):\n"
     "    return [sum(xs[i:i + n]) / n for i in range(len(xs) - n + 1)]\n",
     "from impl import moving_average\n\n\ndef test_window():\n"
     "    assert moving_average([1, 2, 3], 2) == [1.5, 2.5]\n"),
    ("slugify", "F4-text", "D1", "标题连字符未小写",
     "def slugify(title):\n    return '-'.join(title.split())\n",
     "def slugify(title):\n    return '-'.join(title.lower().split())\n",
     "from impl import slugify\n\n\ndef test_case():\n    assert slugify('Hello World') == 'hello-world'\n"),
]

# 同族留出集：族与 TASKS 相同、函数名不重叠，用来测「同族修法」能否迁移
SAME_TASKS = [
    ("round_half_up", "F1-boundary", "D2",
     "round_half_up(x) 应四舍五入到最近整数（.5 向上）：2.5 → 3，-2.5 → -2，2.4 → 2。现在直接截断取整。",
     "def round_half_up(x):\n    return int(x)\n",
     "import math\n\n\ndef round_half_up(x):\n    return int(math.floor(x + 0.5))\n",
     "from impl import round_half_up\n\n\ndef test_half():\n    assert round_half_up(2.5) == 3\n\n\n"
     "def test_negative():\n    assert round_half_up(-2.5) == -2\n\n\n"
     "def test_down():\n    assert round_half_up(2.4) == 2\n"),
    ("dict_chain", "F2-empty", "D2",
     "dict_chain(d, keys, default) 沿 keys 逐层取值，任一层缺键或不是 dict 时返回 default；"
     "现在缺键直接 KeyError。",
     "def dict_chain(d, keys, default):\n    for k in keys:\n        d = d[k]\n    return d\n",
     "def dict_chain(d, keys, default):\n    cur = d\n    for k in keys:\n"
     "        if not isinstance(cur, dict) or k not in cur:\n            return default\n        cur = cur[k]\n    return cur\n",
     "from impl import dict_chain\n\n\ndef test_hit():\n"
     "    assert dict_chain({'a': {'b': 1}}, ['a', 'b'], 0) == 1\n\n\n"
     "def test_missing():\n    assert dict_chain({'a': {}}, ['a', 'b'], 0) == 0\n\n\n"
     "def test_not_dict():\n    assert dict_chain({'a': 1}, ['a', 'b'], 0) == 0\n"),
    ("parse_percent", "F3-contract", "D2",
     "parse_percent(s) 把百分比字符串解析成小数：'12.5%' → 0.125；必须以 % 结尾，否则返回 None；"
     "无法解析也返回 None，不抛异常。",
     "def parse_percent(s):\n    return float(s.strip('%'))\n",
     "def parse_percent(s):\n    if not isinstance(s, str) or not s.strip().endswith('%'):\n        return None\n"
     "    try:\n        return float(s.strip()[:-1]) / 100\n    except ValueError:\n        return None\n",
     "from impl import parse_percent\n\n\ndef test_decimal():\n"
     "    assert parse_percent('12.5%') == 0.125\n\n\n"
     "def test_whole():\n    assert parse_percent('50%') == 0.5\n\n\n"
     "def test_missing_mark():\n    assert parse_percent('50') is None\n"),
    ("kebab_case", "F4-text", "D2",
     "kebab_case(s) 把驼峰、下划线、空格统一成小写连字符：驼峰在词间插入连字符，连续分隔符合并为一个，"
     "首尾不留连字符。现在只替换了下划线。",
     "def kebab_case(s):\n    return s.replace('_', '-')\n",
     "import re\n\n\ndef kebab_case(s):\n    t = re.sub(r'([a-z0-9])([A-Z])', r'\\1-\\2', s)\n"
     "    t = re.sub(r'[\\s_]+', '-', t)\n    t = re.sub(r'-+', '-', t)\n    return t.strip('-').lower()\n",
     "from impl import kebab_case\n\n\ndef test_camel():\n"
     "    assert kebab_case('HelloWorld') == 'hello-world'\n\n\n"
     "def test_separators():\n    assert kebab_case('a_b  C') == 'a-b-c'\n\n\n"
     "def test_edges():\n    assert kebab_case('--x--') == 'x'\n"),
    ("run_length", "F5-aggregate", "D2",
     "run_length(xs) 把连续相同元素压缩成 (值, 次数) 列表：'aab' → [('a', 2), ('b', 1)]，空输入返回空列表。"
     "现在重复元素只记 1 次。",
     "def run_length(xs):\n    out = []\n    for x in xs:\n        if out and out[-1][0] == x:\n"
     "            out[-1] = (x, out[-1][1])\n        else:\n            out.append((x, 1))\n    return out\n",
     "def run_length(xs):\n    out = []\n    for x in xs:\n        if out and out[-1][0] == x:\n"
     "            out[-1] = (x, out[-1][1] + 1)\n        else:\n            out.append((x, 1))\n    return out\n",
     "from impl import run_length\n\n\ndef test_counts():\n"
     "    assert run_length('aab') == [('a', 2), ('b', 1)]\n\n\n"
     "def test_empty():\n    assert run_length([]) == []\n"),
]

# 旧题归档：改题前的 7 道训练题，不参与训练与评测，只用于历史回归对照
LEGACY_TASKS = [
    ("is_even", "F3-contract", "D1", "奇偶判断取反",
     "def is_even(x):\n    return x % 2 == 1\n",
     "def is_even(x):\n    return x % 2 == 0\n",
     "from impl import is_even\n\n\ndef test_even():\n    assert is_even(4) is True and is_even(3) is False\n"),
    ("mean", "F5-aggregate", "D1", "均值分母差一",
     "def mean(xs):\n    return sum(xs) / (len(xs) - 1)\n",
     "def mean(xs):\n    return sum(xs) / len(xs)\n",
     "from impl import mean\n\n\ndef test_mean():\n    assert mean([2, 4]) == 3\n"),
    ("strip_prefix", "F1-boundary", "D1", "前缀剥离多切一位",
     "def strip_prefix(s, prefix):\n    return s[len(prefix) + 1:]\n",
     "def strip_prefix(s, prefix):\n    return s[len(prefix):]\n",
     "from impl import strip_prefix\n\n\ndef test_strip():\n"
     "    assert strip_prefix('ab_rest', 'ab_') == 'rest'\n"),
    ("count_char", "F1-boundary", "D1", "计数少一",
     "def count_char(s, ch):\n    return s.count(ch) - 1\n",
     "def count_char(s, ch):\n    return s.count(ch)\n",
     "from impl import count_char\n\n\ndef test_count():\n    assert count_char('aab', 'a') == 2\n"),
    ("sort_by_len", "F1-boundary", "D1", "排序方向反了",
     "def sort_by_len(items):\n    return sorted(items, key=len, reverse=True)\n",
     "def sort_by_len(items):\n    return sorted(items, key=len)\n",
     "from impl import sort_by_len\n\n\ndef test_order():\n"
     "    assert sort_by_len(['ccc', 'a', 'bb']) == ['a', 'bb', 'ccc']\n"),
    ("first_index", "F1-boundary", "D1",
     "first_index(xs, x) 返回的下标偏移了一位。请修复为返回 x 在列表 xs 中第一次出现的 0-based 下标；"
     "例如 first_index(['a', 'b'], 'b') 返回 1。",
     "def first_index(xs, x):\n    return xs.index(x) + 1\n",
     "def first_index(xs, x):\n    return xs.index(x)\n",
     "from impl import first_index\n\n\ndef test_index():\n"
     "    assert first_index(['a', 'b'], 'b') == 1\n"),
    ("chunk_list", "F1-boundary", "D1", "分块漏掉尾部",
     "def chunk_list(xs, n):\n"
     "    return [xs[i:i + n] for i in range(0, len(xs) - n, n)]\n",
     "def chunk_list(xs, n):\n    return [xs[i:i + n] for i in range(0, len(xs), n)]\n",
     "from impl import chunk_list\n\n\ndef test_chunks():\n"
     "    assert chunk_list([1, 2, 3], 2) == [[1, 2], [3]]\n"),
]

LEVEL_TO_DIFFICULTY = {"D1": "easy", "D2": "medium", "D3": "hard"}

SETS = {
    "train": (TASKS, "benchmark/generated/step", "step"),
    "holdout": (HOLDOUT_TASKS, "benchmark/generated/step_holdout", "step_holdout"),
    "holdout_same": (SAME_TASKS, "benchmark/generated/step_holdout_same", "step_holdout_same"),
    "legacy": (LEGACY_TASKS, "benchmark/generated/step_legacy", "step_legacy"),
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--set", choices=sorted(SETS), default="train")
    parser.add_argument("--out", default="")
    args = parser.parse_args()
    tasks, default_out, set_name = SETS[args.set]
    out = Path(args.out or default_out)
    if out.exists():
        for child in out.iterdir():
            if child.is_dir():
                shutil.rmtree(child)
    tasks_dir = out / "tasks"
    for name, family, level, desc, buggy, fixed, test in tasks:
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
                    "difficulty": LEVEL_TO_DIFFICULTY[level],
                    "tags": [family, level, set_name],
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
        print(f"{task.task_id:<26} broken={broken:<5} fixed={good:<5} {status}")
    print(f"set={args.set} tasks={len(tasks)} failed={len(bad)}")
    return 0 if not bad else 1


if __name__ == "__main__":
    raise SystemExit(main())

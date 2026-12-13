"""W4：从轨迹数据集构建 DPO 偏好对（同一任务的成功轨迹 vs 失败轨迹）。

配对规则：
1. 只用同一划分内的任务（默认 train），训练/验证/测试按任务隔离；
2. chosen 取 success，优先 Token 少的（离策略近、可学）；rejected 取 partial 优先、其次 failure；
3. 每条 pair 的 prompt（system + user）必须完全一致，否则丢弃；
4. 每任务最多 max_pairs 对，低于 max_chars 的 pair 才保留（控制 DPO 序列长度）。
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable

PROMPT_ROLES = {"system", "user"}
POSITIVE = "success"


def split_prompt(messages: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """把消息切成 prompt（连续的 system/user）与后续轨迹。"""
    index = 0
    while index < len(messages) and messages[index].get("role") in PROMPT_ROLES:
        index += 1
    return messages[:index], messages[index:]


def _tokens(row: dict[str, Any], default: int = 10**9) -> int:
    return int(row.get("total_tokens") or default)


def _neg_rank(row: dict[str, Any]) -> tuple[int, int]:
    """partial（公开过、隐藏挂）比 failure 更接近正样本，优先作难负例。"""
    return (0 if row.get("quality") == "partial" else 1, _tokens(row, 0))


def load_rows(path: str | Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def build_pairs(
    rows: Iterable[dict[str, Any]],
    *,
    splits: tuple[str, ...] = ("train",),
    max_pairs: int = 4,
    max_chars: int = 12000,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    dropped: Counter[str] = Counter()
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        if split_of(row) not in splits:
            dropped["other_split"] += 1
            continue
        grouped[row.get("task_id") or ""].append(row)

    pairs: list[dict[str, Any]] = []
    seen: set[str] = set()
    for task_id in sorted(grouped):
        items = grouped[task_id]
        positives = sorted(
            (r for r in items if r.get("quality") == POSITIVE),
            key=lambda r: (_tokens(r), int(r.get("steps") or 99)),
        )
        negatives = sorted(
            (r for r in items if r.get("quality") in ("partial", "failure")), key=_neg_rank
        )
        if not positives:
            dropped["no_positive_task"] += 1
            continue
        if not negatives:
            dropped["no_negative_task"] += 1
            continue
        made = 0
        for index, positive in enumerate(positives):
            if made >= max_pairs:
                break
            negative = negatives[index % len(negatives)]
            prompt, chosen = split_prompt(positive.get("messages") or [])
            prompt_neg, rejected = split_prompt(negative.get("messages") or [])
            if not prompt or not chosen or not rejected:
                dropped["empty_trajectory"] += 1
                continue
            if json.dumps(prompt, sort_keys=True, ensure_ascii=False) != json.dumps(
                prompt_neg, sort_keys=True, ensure_ascii=False
            ):
                dropped["prompt_mismatch"] += 1
                continue
            if json.dumps(chosen, sort_keys=True) == json.dumps(rejected, sort_keys=True):
                dropped["identical_pair"] += 1
                continue
            size = len(json.dumps(chosen, ensure_ascii=False)) + len(
                json.dumps(rejected, ensure_ascii=False)
            )
            if size > max_chars:
                dropped["too_long"] += 1
                continue
            key = hashlib.sha256(
                f"{task_id}\n{json.dumps(prompt, sort_keys=True)}\n"
                f"{json.dumps(chosen, sort_keys=True)}\n{json.dumps(rejected, sort_keys=True)}".encode()
            ).hexdigest()
            if key in seen:
                dropped["duplicate"] += 1
                continue
            seen.add(key)
            made += 1
            pairs.append(
                {
                    "pair_id": f"{task_id}-{positive.get('sample_id')}-{negative.get('sample_id')}",
                    "task_id": task_id,
                    "prompt": prompt,
                    "chosen": chosen,
                    "rejected": rejected,
                    "chosen_quality": positive.get("quality"),
                    "rejected_quality": negative.get("quality"),
                    "chosen_steps": positive.get("steps"),
                    "rejected_steps": negative.get("steps"),
                    "chosen_tokens": positive.get("total_tokens"),
                    "rejected_tokens": negative.get("total_tokens"),
                    "split": split_of(positive),
                }
            )

    per_task = Counter(p["task_id"] for p in pairs)
    stats = {
        "pairs": len(pairs),
        "tasks": len(per_task),
        "per_task": dict(sorted(per_task.items())),
        "dropped": dict(dropped),
        "rejected_quality": dict(Counter(p["rejected_quality"] for p in pairs)),
        "avg_chosen_messages": round(
            sum(len(p["chosen"]) for p in pairs) / max(len(pairs), 1), 2
        ),
        "avg_rejected_messages": round(
            sum(len(p["rejected"]) for p in pairs) / max(len(pairs), 1), 2
        ),
        "avg_chosen_chars": round(
            sum(len(json.dumps(p["chosen"], ensure_ascii=False)) for p in pairs) / max(len(pairs), 1), 1
        ),
        "avg_rejected_chars": round(
            sum(len(json.dumps(p["rejected"], ensure_ascii=False)) for p in pairs) / max(len(pairs), 1), 1
        ),
    }
    return pairs, stats


def split_of(row: dict[str, Any]) -> str:
    """样本划分：优先读显式字段，缺失时回退 stats.json 的任务划分。"""
    return str(row.get("split") or "")


def write_pairs(
    pairs: list[dict[str, Any]], stats: dict[str, Any], out_dir: str | Path, name: str = "train"
) -> dict[str, Path]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{name}.jsonl"
    with path.open("w", encoding="utf-8") as fh:
        for pair in pairs:
            fh.write(json.dumps(pair, ensure_ascii=False) + "\n")
    stats_path = out_dir / f"{name}.stats.json"
    stats_path.write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"pairs": path, "stats": stats_path}

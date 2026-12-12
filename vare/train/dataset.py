"""SFT 数据编码：chat template 逐轮渲染定位 assistant 片段，只对 assistant 段计算损失。

纯 Python，不 import torch；tokenizer 只需实现 apply_chat_template 与 __call__。
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Protocol

MASK_ID = -100


class Tokenizer(Protocol):
    def apply_chat_template(
        self, messages: list[dict[str, Any]], tokenize: bool = False, add_generation_prompt: bool = False
    ) -> str: ...

    def __call__(
        self, text: str, add_special_tokens: bool = False, return_offsets_mapping: bool = False
    ) -> dict[str, Any]: ...


def assistant_spans(
    messages: list[dict[str, Any]], tokenizer: Tokenizer
) -> tuple[str, list[tuple[int, int]]]:
    """返回整体渲染文本与每条 assistant 消息的字符区间 [生成提示末尾, 本轮末尾)。"""
    text = tokenizer.apply_chat_template(messages, tokenize=False)
    spans: list[tuple[int, int]] = []
    for i, msg in enumerate(messages):
        if msg.get("role") != "assistant":
            continue
        head = tokenizer.apply_chat_template(messages[:i], tokenize=False, add_generation_prompt=True)
        turn = tokenizer.apply_chat_template(messages[: i + 1], tokenize=False)
        if not (text.startswith(head) and text.startswith(turn)):
            raise ValueError(f"chat template 渲染不单调，第 {i} 条 assistant 无法定位（需支持前缀渲染）")
        spans.append((len(head), len(turn)))
    return text, spans


def encode_sample(
    messages: list[dict[str, Any]], tokenizer: Tokenizer, max_len: int = 8192, *, mask_id: int = MASK_ID
) -> dict[str, Any]:
    """一条样本 → input_ids / labels；非 assistant 位置 label = mask_id，超长右截断。"""
    text, spans = assistant_spans(messages, tokenizer)
    enc = tokenizer(text, add_special_tokens=False, return_offsets_mapping=True)
    ids = list(enc["input_ids"])
    offsets = list(enc["offset_mapping"])
    if len(ids) != len(offsets):
        raise ValueError("tokenizer 未返回逐 token 偏移（需要 fast tokenizer）")

    labels = [mask_id] * len(ids)
    cursor = 0
    for start, end in spans:
        while cursor < len(offsets) and offsets[cursor][1] <= start:
            cursor += 1
        t = cursor
        while t < len(offsets) and offsets[t][0] < end:
            labels[t] = ids[t]
            t += 1
        cursor = t

    ids = ids[:max_len]
    labels = labels[:max_len]
    return {
        "input_ids": ids,
        "labels": labels,
        "label_tokens": sum(1 for x in labels if x != mask_id),
    }


def read_dataset(path: str | Path, quality: tuple[str, ...] = ("success",)) -> list[dict[str, Any]]:
    """读 JSONL 样本，按质量过滤（quality 为空表示全收）。"""
    rows: list[dict[str, Any]] = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        row = json.loads(line)
        if quality and row.get("quality") not in quality:
            continue
        rows.append(row)
    return rows

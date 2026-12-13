import json

import pytest

from vare.chatml import openai_to_hf
from vare.train.dataset import assistant_spans, encode_sample, read_dataset
from vare.train.sft import TrainConfig, plan, run


class FakeTokenizer:
    """字符级假 tokenizer：模板渲染成 chatml 风格，偏移即字符下标。"""

    def apply_chat_template(self, messages, tokenize=False, add_generation_prompt=False):
        parts = []
        for msg in messages:
            body = msg.get("content") or ""
            for call in msg.get("tool_calls") or []:
                fn = call.get("function") or {}
                payload = {"name": fn.get("name"), "arguments": fn.get("arguments")}
                body += "<tool_call>\n" + json.dumps(payload, ensure_ascii=False) + "\n</tool_call>\n"
            parts.append(f"<|{msg['role']}|>\n{body}<|end|>\n")
        if add_generation_prompt:
            parts.append("<|assistant|>\n")
        return "".join(parts)

    def __call__(self, text, add_special_tokens=False, return_offsets_mapping=False):
        return {
            "input_ids": [ord(c) for c in text],
            "offset_mapping": [(i, i + 1) for i in range(len(text))],
        }


class NonMonotonicTokenizer(FakeTokenizer):
    """渲染三条消息时多出一个字符，破坏前缀性质，用于校验失败路径。"""

    def apply_chat_template(self, messages, tokenize=False, add_generation_prompt=False):
        text = super().apply_chat_template(messages, tokenize, add_generation_prompt)
        return text + "!" if len(messages) == 3 else text


MESSAGES = [
    {"role": "system", "content": "你是编程助手"},
    {"role": "user", "content": "修好 add"},
    {
        "role": "assistant",
        "content": "",
        "tool_calls": [
            {"id": "call_1", "type": "function", "function": {"name": "read_file", "arguments": '{"path": "a.py"}'}}
        ],
    },
    {"role": "tool", "tool_call_id": "call_1", "content": "def add(a,b): return a-b"},
    {"role": "assistant", "content": "已修好"},
]


def _expected_span_lengths(messages, tok):
    lengths = []
    for i, msg in enumerate(messages):
        if msg["role"] != "assistant":
            continue
        head = tok.apply_chat_template(messages[:i], tokenize=False, add_generation_prompt=True)
        turn = tok.apply_chat_template(messages[: i + 1], tokenize=False)
        lengths.append(len(turn) - len(head))
    return lengths


def test_spans_cover_only_assistant_turns():
    tok = FakeTokenizer()
    text, spans = assistant_spans(MESSAGES, tok)
    assert len(spans) == 2
    for (start, end), expect in zip(spans, _expected_span_lengths(MESSAGES, tok)):
        assert end - start == expect
        assert text[:start].endswith("<|assistant|>\n")
        assert text[:end].endswith("<|end|>\n")
    assert text[spans[0][1] : spans[1][0]].startswith("<|tool|>")


def test_labels_mask_non_assistant_tokens():
    tok = FakeTokenizer()
    item = encode_sample(MESSAGES, tok, max_len=10000)
    text = tok.apply_chat_template(MESSAGES, tokenize=False)
    assert len(item["input_ids"]) == len(text)
    assert len(item["labels"]) == len(item["input_ids"])

    spans = assistant_spans(MESSAGES, tok)[1]
    trainable = {i for start, end in spans for i in range(start, end)}
    for i, label in enumerate(item["labels"]):
        if i in trainable:
            assert label == item["input_ids"][i]
        else:
            assert label == -100
    assert item["label_tokens"] == sum(end - start for start, end in spans)
    # 工具调用轮与最终回复轮都要有监督
    assert item["labels"][spans[0][0]] != -100
    assert item["labels"][spans[1][0]] != -100


def test_truncation_keeps_alignment():
    tok = FakeTokenizer()
    total = len(tok.apply_chat_template(MESSAGES, tokenize=False))
    item = encode_sample(MESSAGES, tok, max_len=40)
    assert len(item["input_ids"]) == 40
    assert len(item["labels"]) == 40
    assert item["label_tokens"] == sum(1 for x in item["labels"] if x != -100)
    assert item["label_tokens"] <= total


def test_encode_converts_string_arguments_to_dict():
    """数据里 arguments 是字符串，直接渲染会被二次转义；训练前必须与推理服务同样转 dict。"""
    tok = FakeTokenizer()
    raw = tok.apply_chat_template(MESSAGES, tokenize=False)
    assert '\\"path\\"' in raw  # 未转换：字符串被 json.dumps 转义

    fixed = openai_to_hf(MESSAGES)
    text = tok.apply_chat_template(fixed, tokenize=False)
    assert '"arguments": {"path": "a.py"}' in text
    assert openai_to_hf(MESSAGES)[2]["tool_calls"][0]["function"]["arguments"] == {"path": "a.py"}
    item = encode_sample(fixed, tok, max_len=10000)
    assert item["label_tokens"] > 0


def test_non_monotonic_template_raises():
    with pytest.raises(ValueError, match="渲染不单调"):
        encode_sample(MESSAGES, NonMonotonicTokenizer())


def test_read_dataset_filters_quality(tmp_path):
    path = tmp_path / "d.jsonl"
    rows = [
        {"sample_id": "a", "quality": "success", "messages": []},
        {"sample_id": "b", "quality": "failure", "messages": []},
        {"sample_id": "c", "quality": "partial", "messages": []},
    ]
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    assert [r["sample_id"] for r in read_dataset(path)] == ["a"]
    assert [r["sample_id"] for r in read_dataset(path, ("success", "partial"))] == ["a", "c"]
    assert len(read_dataset(path, ())) == 3


def _write_samples(tmp_path, n=4):
    path = tmp_path / "train.jsonl"
    rows = [
        {"sample_id": f"s{i}", "task_id": f"task_{i}", "quality": "success", "messages": MESSAGES}
        for i in range(n)
    ]
    rows.append({"sample_id": "bad", "task_id": "task_x", "quality": "failure", "messages": MESSAGES})
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    return path


def test_dry_run_reports_plan_without_torch(tmp_path):
    path = _write_samples(tmp_path)
    cfg = TrainConfig(data=str(path), out=str(tmp_path / "adapter"), dry_run=True)
    summary = run(cfg)
    assert summary["dry_run"] is True
    assert summary["samples"] == 4  # failure 被过滤
    assert summary["messages"] == 4 * len(MESSAGES)
    assert summary["effective_batch"] == 16
    assert not (tmp_path / "adapter").exists()


def test_limit_and_plan(tmp_path):
    path = _write_samples(tmp_path, n=6)
    cfg = TrainConfig(data=str(path), dry_run=True, limit=2)
    assert run(cfg)["samples"] == 2
    rows = read_dataset(path)
    assert plan(TrainConfig(), rows)["est_tokens"] == int(
        plan(TrainConfig(), rows)["chars"] / 3.0
    )


def test_empty_selection_raises(tmp_path):
    path = _write_samples(tmp_path)
    cfg = TrainConfig(data=str(path), quality=("unknown",), dry_run=True)
    with pytest.raises(ValueError, match="没有可用样本"):
        run(cfg)

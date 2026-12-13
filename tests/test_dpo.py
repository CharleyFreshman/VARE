import json

import pytest

from vare.chatml import openai_to_hf
from vare.train.dpo import DPOConfig, pair_texts, read_pairs, run

PROMPT = [
    {"role": "system", "content": "你是编程助手"},
    {"role": "user", "content": "把 add 修好"},
]
CHOSEN = [
    {
        "role": "assistant",
        "content": "",
        "tool_calls": [
            {"id": "c1", "type": "function", "function": {"name": "read_file", "arguments": '{"path": "a.py"}'}}
        ],
    },
    {"role": "tool", "tool_call_id": "c1", "content": "def add(a,b): return a-b"},
    {"role": "assistant", "content": "已修好"},
]
REJECTED = [{"role": "assistant", "content": "看起来没问题，不需要改动"}]


class ChatTokenizer:
    """字符级假 tokenizer，渲染成 chatml 风格。"""

    def apply_chat_template(self, messages, tokenize=False, add_generation_prompt=False):
        parts = []
        for msg in messages:
            body = msg.get("content") or ""
            for call in msg.get("tool_calls") or []:
                fn = call.get("function") or {}
                body += "<tool_call>" + json.dumps(fn, ensure_ascii=False) + "</tool_call>"
            parts.append(f"<|{msg['role']}|>\n{body}<|end|>\n")
        if add_generation_prompt:
            parts.append("<|assistant|>\n")
        return "".join(parts)


def _pair(**overrides):
    pair = {
        "pair_id": "task_001-s1-f1",
        "task_id": "task_001",
        "prompt": PROMPT,
        "chosen": CHOSEN,
        "rejected": REJECTED,
        "split": "train",
    }
    pair.update(overrides)
    return pair


def _write(path, pairs):
    path.write_text("\n".join(json.dumps(p, ensure_ascii=False) for p in pairs) + "\n", encoding="utf-8")
    return path


def test_pair_texts_strips_prompt_prefix():
    tok = ChatTokenizer()
    texts = pair_texts(_pair(), tok)
    assert texts["prompt"].endswith("<|assistant|>\n")
    assert texts["prompt"] + texts["chosen"] == tok.apply_chat_template(
        PROMPT + openai_to_hf(CHOSEN), tokenize=False
    )
    assert texts["prompt"] + texts["rejected"] == tok.apply_chat_template(
        PROMPT + openai_to_hf(REJECTED), tokenize=False
    )
    assert texts["chosen"].startswith("<tool_call>")
    assert "已修好" in texts["chosen"] and "不需要改动" in texts["rejected"]


def test_pair_texts_converts_string_arguments():
    tok = ChatTokenizer()
    texts = pair_texts(_pair(), tok)
    # arguments 字符串必须转 dict，否则模板二次转义，与推理服务不一致
    assert '"path": "a.py"' in texts["chosen"]
    assert '\\"path\\"' not in texts["chosen"]


def test_pair_texts_detects_non_monotonic_template():
    class Broken(ChatTokenizer):
        """prompt 之后的渲染多出一个字符，破坏前缀性质。"""

        def apply_chat_template(self, messages, tokenize=False, add_generation_prompt=False):
            text = super().apply_chat_template(messages, tokenize, add_generation_prompt)
            return "X" + text if len(messages) > len(PROMPT) else text

    with pytest.raises(ValueError, match="渲染不单调"):
        pair_texts(_pair(), Broken())


def test_read_pairs_skips_blank_lines(tmp_path):
    path = tmp_path / "pairs.jsonl"
    path.write_text("\n" + json.dumps(_pair()) + "\n\n", encoding="utf-8")
    assert [p["pair_id"] for p in read_pairs(path)] == ["task_001-s1-f1"]


def test_dry_run_reports_plan_without_torch(tmp_path):
    path = _write(tmp_path / "train.jsonl", [_pair(), _pair(pair_id="task_002-s2-f2", task_id="task_002")])
    cfg = DPOConfig(data=str(path), out=str(tmp_path / "adapter"), dry_run=True)
    summary = run(cfg)
    assert summary["dry_run"] is True
    assert summary["pairs"] == 2
    assert summary["tasks"] == 2
    assert summary["effective_batch"] == 8
    assert summary["est_tokens"] > 0
    assert not (tmp_path / "adapter").exists()


def test_limit_applies_before_training(tmp_path):
    pairs = [_pair(pair_id=f"p{i}") for i in range(3)]
    path = _write(tmp_path / "train.jsonl", pairs)
    summary = run(DPOConfig(data=str(path), dry_run=True, limit=2))
    assert summary["pairs"] == 2


def test_empty_pairs_raise(tmp_path):
    path = tmp_path / "train.jsonl"
    path.write_text("", encoding="utf-8")
    with pytest.raises(ValueError, match="没有可用偏好对"):
        run(DPOConfig(data=str(path), dry_run=True))

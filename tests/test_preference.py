import json

from vare.data.preference import build_pairs, split_prompt, write_pairs

PROMPT = [
    {"role": "system", "content": "你是编程助手"},
    {"role": "user", "content": "把 add 修好"},
]


def _row(sample_id, task_id, quality, completion, split="train", tokens=1000, steps=3):
    return {
        "sample_id": sample_id,
        "task_id": task_id,
        "quality": quality,
        "split": split,
        "total_tokens": tokens,
        "steps": steps,
        "messages": PROMPT + completion,
    }


def _completion(text, path="a.py"):
    return [
        {
            "role": "assistant",
            "content": "",
            "tool_calls": [
                {"id": "c1", "type": "function", "function": {"name": "read_file", "arguments": f'{{"path": "{path}"}}'}}
            ],
        },
        {"role": "tool", "tool_call_id": "c1", "content": "def add(a,b): return a-b"},
        {"role": "assistant", "content": text},
    ]


def test_split_prompt_cuts_at_first_trajectory_message():
    messages = PROMPT + _completion("已修好")
    prompt, rest = split_prompt(messages)
    assert prompt == PROMPT
    assert rest == _completion("已修好")


def test_build_pairs_pairs_success_with_failure():
    rows = [
        _row("s1", "task_001", "success", _completion("修好了", "a.py"), tokens=900),
        _row("f1", "task_001", "failure", _completion("改坏了", "b.py"), tokens=700),
        _row("p1", "task_001", "partial", _completion("只改一半", "c.py"), tokens=800),
    ]
    pairs, stats = build_pairs(rows)
    assert stats["pairs"] == 1
    assert pairs[0]["task_id"] == "task_001"
    assert pairs[0]["chosen"] == _completion("修好了", "a.py")
    # partial 比 failure 更接近正样本，优先作难负例
    assert pairs[0]["rejected"] == _completion("只改一半", "c.py")
    assert pairs[0]["rejected_quality"] == "partial"
    assert pairs[0]["chosen_quality"] == "success"


def test_build_pairs_skips_other_splits_and_unpaired_tasks():
    rows = [
        _row("s1", "task_001", "success", _completion("ok")),
        _row("f1", "task_001", "failure", _completion("bad")),
        _row("s2", "task_002", "success", _completion("ok"), split="val"),
        _row("f2", "task_002", "failure", _completion("bad"), split="val"),
        _row("s3", "task_003", "success", _completion("ok")),
        _row("f4", "task_004", "failure", _completion("bad")),
    ]
    pairs, stats = build_pairs(rows, splits=("train",))
    assert [p["task_id"] for p in pairs] == ["task_001"]
    assert stats["dropped"]["other_split"] == 2
    assert stats["dropped"]["no_positive_task"] == 1
    assert stats["dropped"]["no_negative_task"] == 1


def test_build_pairs_respects_max_pairs_and_uses_distinct_negatives():
    rows = [_row(f"s{i}", "task_001", "success", _completion(f"ok{i}"), tokens=100 + i) for i in range(3)]
    rows += [_row(f"f{i}", "task_001", "failure", _completion(f"bad{i}"), tokens=50 + i) for i in range(2)]
    pairs, _ = build_pairs(rows, max_pairs=2)
    assert len(pairs) == 2
    assert [p["chosen"] for p in pairs] == [_completion("ok0"), _completion("ok1")]
    assert len({json.dumps(p["rejected"]) for p in pairs}) == 2


def test_build_pairs_drops_prompt_mismatch_and_long_pairs():
    other_prompt = [PROMPT[0], {"role": "user", "content": "另一个目标"}]
    mismatch = {
        "sample_id": "f1",
        "task_id": "task_001",
        "quality": "failure",
        "split": "train",
        "total_tokens": 10,
        "steps": 2,
        "messages": other_prompt + _completion("bad"),
    }
    huge = _row("f2", "task_002", "failure", _completion("x" * 9000))
    rows = [
        _row("s1", "task_001", "success", _completion("ok")),
        mismatch,
        _row("s2", "task_002", "success", _completion("ok")),
        huge,
    ]
    pairs, stats = build_pairs(rows, max_chars=2000)
    assert pairs == []
    assert stats["dropped"]["prompt_mismatch"] == 1
    assert stats["dropped"]["too_long"] == 1


def test_build_pairs_shape_fields():
    rows = [
        _row("s1", "task_009", "success", _completion("ok"), tokens=500, steps=4),
        _row("f1", "task_009", "failure", _completion("bad"), tokens=300, steps=2),
    ]
    pairs, _ = build_pairs(rows)
    pair = pairs[0]
    assert pair["pair_id"] == "task_009-s1-f1"
    assert pair["prompt"] == PROMPT
    assert pair["chosen_tokens"] == 500 and pair["rejected_tokens"] == 300
    assert pair["split"] == "train"


def test_write_pairs_roundtrip(tmp_path):
    rows = [
        _row("s1", "task_001", "success", _completion("ok")),
        _row("f1", "task_001", "failure", _completion("bad")),
    ]
    pairs, stats = build_pairs(rows)
    paths = write_pairs(pairs, stats, tmp_path)
    lines = paths["pairs"].read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    assert json.loads(lines[0])["task_id"] == "task_001"
    assert json.loads(paths["stats"].read_text(encoding="utf-8"))["pairs"] == 1


def test_no_pairs_when_no_success():
    rows = [_row("f1", "task_001", "failure", _completion("bad"))]
    pairs, stats = build_pairs(rows)
    assert pairs == []
    assert stats["pairs"] == 0
    assert stats["dropped"]["no_positive_task"] == 1

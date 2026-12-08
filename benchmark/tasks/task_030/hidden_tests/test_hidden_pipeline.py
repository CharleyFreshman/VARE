import csv
import json

import pytest

from backends import BackendUnavailable, BadOutput, RateLimited, ServerError
from judge import Judge, RetryPolicy
from runner import run_items

PASSAGES = [("R1", "S1", "wetland carbon stock")]


class FakeBackend:
    def __init__(self, name, script=(1,)):
        self.name = name
        self.script = list(script)
        self.calls = 0

    def ask(self, statement, passages):
        self.calls += 1
        act = self.script[min(self.calls, len(self.script)) - 1]
        if isinstance(act, BaseException):
            raise act
        return act


class FakeLocator:
    def __init__(self):
        self.calls = 0

    def locate(self, statement):
        self.calls += 1
        unit = ("R1", "S1", "text of " + statement)
        return unit, [unit]


def build(backends, max_attempts=3, base_delay=0.5, max_delay=8.0):
    slept = []
    judge = Judge(backends, RetryPolicy(max_attempts, base_delay, max_delay), sleep=slept.append)
    return judge, slept


def test_mixed_failures_reach_third_backend_with_bounded_calls():
    a = FakeBackend("a", [RateLimited("429")])
    b = FakeBackend("b", [ServerError("502 bad gateway")])
    c = FakeBackend("c", [1])
    judge, slept = build([a, b, c])
    assert judge.label("wetland carbon stock", PASSAGES) == 1
    assert (a.calls, b.calls, c.calls) == (3, 3, 1)
    assert len(slept) == 4
    assert judge.dead == set()


def test_backoff_is_capped_by_max_delay():
    a = FakeBackend("a", [ServerError("timeout")])
    b = FakeBackend("b", [0])
    judge, slept = build([a, b], max_attempts=4, base_delay=1.0, max_delay=1.5)
    assert judge.label("wetland carbon stock", PASSAGES) == 0
    assert slept == [1.0, 1.5, 1.5]


def test_all_backends_dead_falls_back_to_rule():
    a = FakeBackend("a", [BackendUnavailable("401 sk-abc123")])
    b = FakeBackend("b", [BackendUnavailable("403 forbidden")])
    judge, slept = build([a, b])
    assert judge.label("wetland carbon stock", PASSAGES) in (0, 1)
    assert judge.label("wetland 2040 stock", PASSAGES) == 0
    assert judge.label("wetland carbon stock is not lost", PASSAGES) == 0
    assert judge.dead == {"a", "b"}
    assert slept == []


def test_threaded_duplicates_label_once_and_keep_all_rows(tmp_path):
    out = tmp_path / "out.csv"
    ck = tmp_path / "ckpt.jsonl"
    b = FakeBackend("a", [1])
    judge, _ = build([b])
    items = [{"ID": str(i), "raw_input": "alpha" if i % 2 else "beta"} for i in range(1, 7)]
    rows = run_items(items, judge, FakeLocator(), str(out), str(ck), workers=4)
    assert b.calls == 2
    assert len(rows) == 6
    assert [r["ID"] for r in rows] == ["1", "2", "3", "4", "5", "6"]
    assert len(list(csv.DictReader(open(out, encoding="utf-8")))) == 6
    assert [r["review_id"] for r in rows] == ["R1"] * 6


def test_truncated_checkpoint_tail_is_ignored(tmp_path):
    out = tmp_path / "out.csv"
    ck = tmp_path / "ckpt.jsonl"
    good = {"stmt": "alpha", "review_id": "R9", "section_name": "S9", "label": 0}
    ck.write_text(json.dumps(good) + "\n" + '{"stmt": "beta", "review_', encoding="utf-8")
    b = FakeBackend("a", [1])
    judge, _ = build([b])
    rows = run_items([{"ID": "1", "raw_input": "alpha"}, {"ID": "2", "raw_input": "beta"}],
                     judge, FakeLocator(), str(out), str(ck))
    assert b.calls == 1
    assert rows[0] == {"ID": "1", "review_id": "R9", "section_name": "S9", "label": 0}
    assert rows[1]["review_id"] == "R1"
    assert len(ck.read_text(encoding="utf-8").strip().splitlines()) == 2


def test_duplicate_inputs_keep_each_id(tmp_path):
    out = tmp_path / "out.csv"
    ck = tmp_path / "ckpt.jsonl"
    judge, _ = build([FakeBackend("a", [1])])
    items = [{"ID": "x1", "raw_input": "same"}, {"ID": "x2", "raw_input": "same"},
             {"ID": "x3", "raw_input": "other"}]
    rows = run_items(items, judge, FakeLocator(), str(out), str(ck))
    assert [r["ID"] for r in rows] == ["x1", "x2", "x3"]
    assert rows[0]["review_id"] == rows[1]["review_id"] == "R1"
    assert len(rows) == len(items)


def test_secret_never_lands_in_errors():
    a = FakeBackend("a", [RateLimited("429 body=sk-abc123 leaked")])
    b = FakeBackend("b", [ServerError("timeout key sk-abc999")])
    judge, _ = build([a, b], max_attempts=2)
    judge.label("wetland carbon stock", PASSAGES)
    blob = json.dumps(judge.errors, ensure_ascii=False)
    assert "sk-abc123" not in blob
    assert "sk-abc999" not in blob
    assert judge.errors
    assert {e["error_type"] for e in judge.errors} == {"RateLimited", "ServerError"}


def test_bad_output_is_single_attempt_and_not_dead():
    a = FakeBackend("a", [BadOutput("unparsable")])
    b = FakeBackend("b", [None])
    c = FakeBackend("c", [0])
    judge, slept = build([a, b, c])
    assert judge.label("wetland carbon stock", PASSAGES) == 0
    assert (a.calls, b.calls, c.calls) == (1, 1, 1)
    assert judge.dead == set()
    assert slept == []
    assert [e["error_type"] for e in judge.errors] == ["BadOutput", "BadOutput"]

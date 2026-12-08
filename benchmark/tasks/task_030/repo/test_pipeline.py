import csv

from backends import BackendUnavailable, BadOutput, RateLimited
from judge import Judge, RetryPolicy
from runner import run_items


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
    def locate(self, statement):
        unit = ("R1", "S1", "text of " + statement)
        return unit, [unit]


def build(backends):
    slept = []
    judge = Judge(backends, RetryPolicy(max_attempts=3, base_delay=0.5, max_delay=8.0),
                  sleep=slept.append)
    return judge, slept


PASSAGES = [("R1", "S1", "wetland carbon stock")]


def test_rate_limited_then_success():
    b = FakeBackend("a", [RateLimited("429 too many requests"), 1])
    judge, slept = build([b])
    assert judge.label("wetland carbon stock", PASSAGES) == 1
    assert b.calls == 2
    assert slept == [0.5]
    assert "a" not in judge.dead


def test_auth_failure_marks_dead_and_switches():
    a = FakeBackend("a", [BackendUnavailable("401 unauthorized")])
    b = FakeBackend("b", [0])
    judge, slept = build([a, b])
    assert judge.label("wetland carbon stock", PASSAGES) == 0
    assert a.calls == 1
    assert "a" in judge.dead
    assert "b" not in judge.dead
    assert slept == []


def test_bad_output_moves_on_without_retry():
    a = FakeBackend("a", [BadOutput("输出无法解析")])
    b = FakeBackend("b", [1])
    judge, slept = build([a, b])
    assert judge.label("wetland carbon stock", PASSAGES) == 1
    assert a.calls == 1
    assert "a" not in judge.dead
    assert slept == []


def test_resume_only_labels_new_statement(tmp_path):
    out = tmp_path / "out.csv"
    ck = tmp_path / "ckpt.jsonl"
    b = FakeBackend("a", [1])
    judge, _ = build([b])
    items = [{"ID": "1", "raw_input": "alpha"}, {"ID": "2", "raw_input": "beta"}]
    run_items(items, judge, FakeLocator(), str(out), str(ck))
    assert b.calls == 2
    run_items(items + [{"ID": "3", "raw_input": "gamma"}], judge, FakeLocator(), str(out), str(ck))
    assert b.calls == 3
    rows = list(csv.DictReader(open(out, encoding="utf-8")))
    assert [r["ID"] for r in rows] == ["1", "2", "3"]

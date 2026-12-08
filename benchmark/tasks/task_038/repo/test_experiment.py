import pytest

from experiment import ExperimentRunner, StageGuard
from ledger import Ledger


class MockTrainer:
    def __init__(self, metrics=None):
        self.metrics = {"accuracy": 0.9} if metrics is None else metrics
        self.calls = []

    def __call__(self, config, seed):
        self.calls.append((dict(config), seed))
        return dict(self.metrics)


def _runner(tmp_path, stage, authorized=False, trainer=None):
    ledger = Ledger(str(tmp_path / "runs.jsonl"))
    guard = StageGuard(stage, authorized_full=authorized)
    return ExperimentRunner(trainer or MockTrainer(), ledger, guard), ledger


def test_dev_and_full_runs(tmp_path):
    cfg = {"lr": 0.1, "model": "tiny"}
    dev, ledger = _runner(tmp_path, "dev")
    r1 = dev.run(cfg, seed=1)
    r2 = dev.run(cfg, seed=2)
    full, _ = _runner(tmp_path, "full", authorized=True, trainer=dev.trainer)
    r3 = full.run(cfg, seed=1)

    assert [r["status"] for r in (r1, r2, r3)] == ["ok", "ok", "ok"]
    assert r3["stage"] == "full"
    assert len({r["run_id"] for r in ledger.records()}) == 3
    assert len(ledger.records()) == 6
    assert ledger.find(r1["run_id"])["metrics"] == {"accuracy": 0.9}


def test_second_full_run_rejected(tmp_path):
    full, _ = _runner(tmp_path, "full", authorized=True)
    full.run({"lr": 0.2}, seed=1)
    with pytest.raises(PermissionError):
        full.run({"lr": 0.2}, seed=2)


def test_failed_run_is_recorded(tmp_path):
    def boom(config, seed):
        raise RuntimeError("训练崩溃")

    runner, ledger = _runner(tmp_path, "dev", trainer=boom)
    record = runner.run({"lr": 0.3}, seed=1)
    assert record["status"] == "failed"
    assert ledger.find(record["run_id"])["status"] == "failed"

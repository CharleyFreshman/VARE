import pytest

from experiment import ExperimentRunner, StageGuard
from ledger import Ledger


class Train:
    def __init__(self, metrics=None):
        self.metrics = {"accuracy": 0.5} if metrics is None else metrics

    def __call__(self, config, seed):
        return dict(self.metrics)


class StepClock:
    def __init__(self, step):
        self.now = 0.0
        self.step = step

    def __call__(self):
        self.now += self.step
        return self.now


def _runner(tmp_path, stage="dev", authorized=False, trainer=None, budget=5.0, clock=None):
    ledger = Ledger(str(tmp_path / "ledger.jsonl"))
    guard = StageGuard(stage, authorized_full=authorized)
    kwargs = {"budget_s": budget}
    if clock is not None:
        kwargs["clock"] = clock
    return ExperimentRunner(trainer or Train(), ledger, guard, **kwargs), ledger


def test_resume_interrupted_run(tmp_path):
    runner, ledger = _runner(tmp_path)
    cfg = {"lr": 0.1}
    run_id = runner.run_id_for(cfg, 1)
    ledger.append({
        "run_id": run_id,
        "config_hash": runner.config_hash(cfg),
        "seed": 1,
        "stage": "dev",
        "status": "running",
        "metrics": {},
        "elapsed_s": 0.0,
    })

    with pytest.raises(ValueError):
        runner.run(cfg, 1)

    record = runner.run(cfg, 1, resume=True)
    assert record["status"] == "ok"
    assert ledger.find(run_id)["status"] == "ok"


def test_duplicate_finished_run_rejected(tmp_path):
    runner, _ = _runner(tmp_path)
    runner.run({"lr": 0.1}, 1)
    with pytest.raises(ValueError):
        runner.run({"lr": 0.1}, 1)


def test_failed_record_kept_and_locked(tmp_path):
    def boom(config, seed):
        raise RuntimeError("boom")

    runner, ledger = _runner(tmp_path, trainer=boom)
    record = runner.run({"lr": 0.1}, 1)
    assert record["status"] == "failed"

    with pytest.raises(ValueError):
        runner.run({"lr": 0.1}, 1)

    statuses = [r["status"] for r in ledger.records() if r["run_id"] == record["run_id"]]
    assert statuses == ["running", "failed"]


def test_seed_changes_run_id(tmp_path):
    runner, _ = _runner(tmp_path)
    first = runner.run({"lr": 0.1}, 1)
    second = runner.run({"lr": 0.1}, 2)
    assert first["run_id"] != second["run_id"]


def test_budget_exhausted_marks_timeout(tmp_path):
    runner, ledger = _runner(tmp_path, budget=1.5, clock=StepClock(2.0))
    record = runner.run({"lr": 0.1}, 1)
    assert record["status"] == "timeout"
    assert record["elapsed_s"] > 1.5
    assert ledger.find(record["run_id"])["status"] == "timeout"


def test_metrics_have_no_labels(tmp_path):
    class Leaky:
        def __call__(self, config, seed):
            return {"accuracy": 0.8, "val_loss": 0.1, "y_true": [1, 2, 3], "labels": [1, 2, 3]}

    runner, _ = _runner(tmp_path, trainer=Leaky())
    record = runner.run({"lr": 0.1}, 1)
    text = (tmp_path / "ledger.jsonl").read_text(encoding="utf-8")
    assert "y_true" not in text
    assert "labels" not in text
    assert set(record["metrics"]) == {"accuracy", "val_loss"}


def test_dev_guard_cannot_enter_full():
    guard = StageGuard("dev")
    assert guard.check("deadbeef") is True
    with pytest.raises(PermissionError):
        guard.check("deadbeef", full=True)


def test_full_requires_authorization(tmp_path):
    runner, ledger = _runner(tmp_path, stage="full", authorized=False)
    with pytest.raises(PermissionError):
        runner.run({"lr": 0.1}, 1)
    assert ledger.records() == []


def test_ledger_skips_corrupt_lines(tmp_path):
    path = tmp_path / "l.jsonl"
    ledger = Ledger(str(path))
    ledger.append({"run_id": "a", "status": "ok"})
    with open(path, "a", encoding="utf-8") as f:
        f.write("{broken json\n")
    ledger.append({"run_id": "b", "status": "ok"})
    assert [r["run_id"] for r in Ledger(str(path)).records()] == ["a", "b"]

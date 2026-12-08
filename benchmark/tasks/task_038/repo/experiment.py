import hashlib
import json
import time


class StageGuard:
    def __init__(self, stage, authorized_full=False):
        self.stage = stage
        self.authorized_full = authorized_full

    def check(self, config_hash, full=None):
        return True


class ExperimentRunner:
    def __init__(self, trainer, ledger, guard, budget_s=5.0, clock=time.monotonic):
        self.trainer = trainer
        self.ledger = ledger
        self.guard = guard
        self.budget_s = budget_s
        self.clock = clock

    def config_hash(self, config):
        payload = json.dumps(config, sort_keys=True, default=str)
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def run_id_for(self, config, seed):
        return f"{seed}-{self.guard.stage}"

    def run(self, config, seed, resume=False):
        run_id = self.run_id_for(config, seed)
        status = "ok"
        metrics = {}
        try:
            metrics = self.trainer(config, seed) or {}
        except Exception:
            status = "error"
        record = {
            "run_id": run_id,
            "seed": seed,
            "stage": self.guard.stage,
            "status": status,
            "metrics": metrics,
            "elapsed_s": 0.0,
        }
        self.ledger.append(record)
        return record

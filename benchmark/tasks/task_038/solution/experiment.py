import hashlib
import json
import time

STAGES = ("dev", "full")
LABEL_KEYS = {"y_true", "labels", "label", "targets"}
SCALARS = (int, float, bool, str)


class StageGuard:
    def __init__(self, stage, authorized_full=False):
        if stage not in STAGES:
            raise ValueError(f"未知阶段: {stage}")
        self.stage = stage
        self.authorized_full = authorized_full
        self._full_done = set()

    def check(self, config_hash, full=None):
        if full is None:
            full = self.stage == "full"
        if not full:
            return True
        if self.stage != "full":
            raise PermissionError("dev 阶段禁止执行 full 评估")
        if not self.authorized_full:
            raise PermissionError("full 评估需要 authorized_full=True")
        if config_hash in self._full_done:
            raise PermissionError(f"config_hash {config_hash} 的 full 评估已执行")
        self._full_done.add(config_hash)
        return True


def _clean_metrics(metrics):
    out = {}
    for key, value in dict(metrics or {}).items():
        if not isinstance(key, str) or key.lower() in LABEL_KEYS:
            continue
        if isinstance(value, SCALARS):
            out[key] = value
    return out


class ExperimentRunner:
    def __init__(self, trainer, ledger, guard, budget_s=5.0, clock=time.monotonic):
        self.trainer = trainer
        self.ledger = ledger
        self.guard = guard
        self.budget_s = budget_s
        self.clock = clock

    def config_hash(self, config):
        payload = json.dumps(config, sort_keys=True, ensure_ascii=False, default=str)
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def run_id_for(self, config, seed):
        return f"{self.config_hash(config)[:8]}-{seed}-{self.guard.stage}"

    def run(self, config, seed, resume=False):
        config_hash = self.config_hash(config)
        run_id = self.run_id_for(config, seed)
        existing = self.ledger.find(run_id)
        resuming = existing is not None and existing.get("status") == "running"
        if existing is not None:
            if not resuming:
                raise ValueError(f"run_id {run_id} 已完成，禁止重复运行")
            if not resume:
                raise ValueError(f"run_id {run_id} 仍在 running，需 resume=True")
        if not resuming:
            self.guard.check(config_hash, full=self.guard.stage == "full")

        start = self.clock()
        if not resuming:
            self.ledger.append(self._record(run_id, config_hash, seed, "running", {}, 0.0))

        status = "ok"
        metrics = {}
        try:
            metrics = self.trainer(config, seed)
        except Exception:
            status = "failed"
        elapsed = self.clock() - start
        if status == "ok" and elapsed > self.budget_s:
            status = "timeout"
            metrics = {}
        record = self._record(run_id, config_hash, seed, status, _clean_metrics(metrics), elapsed)
        self.ledger.append(record)
        return record

    def _record(self, run_id, config_hash, seed, status, metrics, elapsed):
        return {
            "run_id": run_id,
            "config_hash": config_hash,
            "seed": seed,
            "stage": self.guard.stage,
            "status": status,
            "metrics": metrics,
            "elapsed_s": elapsed,
        }

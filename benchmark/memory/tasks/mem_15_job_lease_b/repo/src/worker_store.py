from dataclasses import dataclass

PENDING = "PENDING"
ACTIVE = "ACTIVE"
COMPLETE = "COMPLETE"
ERROR = "ERROR"
END_STATES = {COMPLETE, ERROR}


@dataclass
class WorkItem:
    work_id: str
    account: str
    token_ref: str = ""
    status: str = PENDING
    retries: int = 0
    lease_end: float | None = None


class WorkerPool:
    def __init__(self, clock=None):
        self._items: dict[str, WorkItem] = {}
        self._clock = clock or (lambda: 0.0)

    def put(self, job):
        self._items[job.work_id] = job
        return job

    def get(self, work_id):
        return self._items.get(work_id)

    def grab(self, work_id, account, window_s):
        job = self._items.get(work_id)
        if job is None or job.account != account or job.status in END_STATES:
            return None
        if job.status == ACTIVE:
            return None
        job.status = ACTIVE
        job.retries += 1
        job.lease_end = self._clock() + window_s
        return job

    def mark_done(self, work_id, ok=True):
        job = self._items.get(work_id)
        if job is None:
            return None
        job.status = COMPLETE if ok else ERROR
        job.lease_end = None
        return job

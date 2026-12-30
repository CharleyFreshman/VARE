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
        if window_s <= 0:
            raise ValueError("window_s 必须大于 0")
        job = self._items.get(work_id)
        if job is None or job.account != account or job.status in END_STATES:
            return None
        now = self._clock()
        if job.status == ACTIVE and job.lease_end is not None and job.lease_end > now:
            return None
        job.status = ACTIVE
        job.retries += 1
        job.lease_end = now + window_s
        return job

    def push_expiry(self, work_id, account, window_s):
        if window_s <= 0:
            raise ValueError("window_s 必须大于 0")
        job = self._items.get(work_id)
        if job is None or job.account != account or job.status != ACTIVE:
            return None
        now = self._clock()
        if job.lease_end is None or job.lease_end <= now:
            return None
        job.lease_end = now + window_s
        return job

    def mark_done(self, work_id, ok=True):
        job = self._items.get(work_id)
        if job is None:
            return None
        if job.status in END_STATES:
            return job
        job.status = COMPLETE if ok else ERROR
        job.lease_end = None
        return job

    def retry_job(self, account, work_id):
        job = self._items.get(work_id)
        if job is None or job.account != account or job.status != ERROR:
            return None
        job.status = PENDING
        job.lease_end = None
        return job

    def list_items(self, account):
        return sorted(
            (job for job in self._items.values() if job.account == account),
            key=lambda job: job.work_id,
        )

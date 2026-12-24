from dataclasses import dataclass

QUEUED = "QUEUED"
RUNNING = "RUNNING"
DONE = "DONE"
FAILED = "FAILED"
TERMINAL = {DONE, FAILED}


@dataclass
class Job:
    job_id: str
    tenant: str
    request_id: str = ""
    status: str = QUEUED
    attempts: int = 0
    lease_until: float | None = None


class Queue:
    def __init__(self, clock=None):
        self._jobs: dict[str, Job] = {}
        self._clock = clock or (lambda: 0.0)

    def put(self, job):
        self._jobs[job.job_id] = job
        return job

    def get(self, job_id):
        return self._jobs.get(job_id)

    def claim(self, job_id, tenant, lease_s):
        job = self._jobs.get(job_id)
        if job is None or job.tenant != tenant or job.status in TERMINAL:
            return None
        now = self._clock()
        if job.status == RUNNING and job.lease_until is not None and job.lease_until > now:
            return None
        job.status = RUNNING
        job.attempts += 1
        job.lease_until = now + lease_s
        return job

    def finish(self, job_id, ok=True):
        job = self._jobs.get(job_id)
        if job is None:
            return None
        job.status = DONE if ok else FAILED
        job.lease_until = None
        return job

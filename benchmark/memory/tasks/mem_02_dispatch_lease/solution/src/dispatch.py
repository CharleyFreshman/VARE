import itertools

from jobs import Job

_SEQ = itertools.count(1)


def submit(queue, tenant, request_id):
    key = (tenant, request_id)
    for job in queue._jobs.values():
        if (job.tenant, job.request_id) == key:
            return job
    job = Job(job_id=f"job-{next(_SEQ)}", tenant=tenant, request_id=request_id)
    return queue.put(job)


def run_once(queue, tenant, job_id, lease_s=30):
    job = queue.claim(job_id, tenant, lease_s)
    if job is None:
        return None
    queue.finish(job_id, ok=True)
    return job

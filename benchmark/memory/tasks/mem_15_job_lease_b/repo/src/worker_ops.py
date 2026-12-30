import itertools

from worker_store import WorkItem

_COUNTER = itertools.count(1)


def enqueue(queue, account, token_ref):
    job = WorkItem(work_id=f"work-{next(_COUNTER)}", account=account, token_ref=token_ref)
    return queue.put(job)


def do_once(queue, account, work_id, window_s=30):
    job = queue.grab(work_id, account, window_s)
    if job is None:
        return None
    queue.mark_done(work_id, ok=True)
    return job

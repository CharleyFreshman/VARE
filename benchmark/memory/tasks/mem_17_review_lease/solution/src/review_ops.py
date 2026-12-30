import itertools

from review_store import Review

_COUNTER = itertools.count(1)


def file_review(queue, team, doc_key):
    for job in queue._reviews.values():
        if job.team == team and job.doc_key == doc_key:
            return job
    job = Review(review_id=f"review-{next(_COUNTER)}", team=team, doc_key=doc_key)
    return queue.put(job)


def review_once(queue, team, review_id, hold_s=30):
    job = queue.pick(review_id, team, hold_s)
    if job is None:
        return None
    queue.resolve(review_id, ok=True)
    return job

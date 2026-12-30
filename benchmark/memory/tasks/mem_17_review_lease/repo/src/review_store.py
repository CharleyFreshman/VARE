from dataclasses import dataclass

NEW = "NEW"
ASSIGNED = "ASSIGNED"
APPROVED = "APPROVED"
REJECTED = "REJECTED"
DONE_STATES = {APPROVED, REJECTED}


@dataclass
class Review:
    review_id: str
    team: str
    doc_key: str = ""
    status: str = NEW
    tries: int = 0
    lease_end: float | None = None


class ReviewQueue:
    def __init__(self, clock=None):
        self._reviews: dict[str, Review] = {}
        self._clock = clock or (lambda: 0.0)

    def put(self, job):
        self._reviews[job.review_id] = job
        return job

    def get(self, review_id):
        return self._reviews.get(review_id)

    def pick(self, review_id, team, hold_s):
        job = self._reviews.get(review_id)
        if job is None or job.team != team or job.status in DONE_STATES:
            return None
        if job.status == ASSIGNED:
            return None
        job.status = ASSIGNED
        job.tries += 1
        job.lease_end = self._clock() + hold_s
        return job

    def resolve(self, review_id, ok=True):
        job = self._reviews.get(review_id)
        if job is None:
            return None
        job.status = APPROVED if ok else REJECTED
        job.lease_end = None
        return job

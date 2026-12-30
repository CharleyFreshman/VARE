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
        if hold_s <= 0:
            raise ValueError("hold_s 必须大于 0")
        job = self._reviews.get(review_id)
        if job is None or job.team != team or job.status in DONE_STATES:
            return None
        now = self._clock()
        if job.status == ASSIGNED and job.lease_end is not None and job.lease_end > now:
            return None
        job.status = ASSIGNED
        job.tries += 1
        job.lease_end = now + hold_s
        return job

    def refresh(self, review_id, team, hold_s):
        if hold_s <= 0:
            raise ValueError("hold_s 必须大于 0")
        job = self._reviews.get(review_id)
        if job is None or job.team != team or job.status != ASSIGNED:
            return None
        now = self._clock()
        if job.lease_end is None or job.lease_end <= now:
            return None
        job.lease_end = now + hold_s
        return job

    def resolve(self, review_id, ok=True):
        job = self._reviews.get(review_id)
        if job is None:
            return None
        if job.status in DONE_STATES:
            return job
        job.status = APPROVED if ok else REJECTED
        job.lease_end = None
        return job

    def reopen(self, team, review_id):
        job = self._reviews.get(review_id)
        if job is None or job.team != team or job.status != REJECTED:
            return None
        job.status = NEW
        job.lease_end = None
        return job

    def by_team(self, team):
        return sorted(
            (job for job in self._reviews.values() if job.team == team),
            key=lambda job: job.review_id,
        )

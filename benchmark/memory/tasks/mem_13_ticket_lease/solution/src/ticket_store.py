from dataclasses import dataclass

OPEN = "OPEN"
WORKING = "WORKING"
CLOSED = "CLOSED"
REJECTED = "REJECTED"
FINAL_STATES = {CLOSED, REJECTED}


@dataclass
class Ticket:
    ticket_id: str
    workspace: str
    case_ref: str = ""
    status: str = OPEN
    tries: int = 0
    expires_at: float | None = None


class TicketBoard:
    def __init__(self, clock=None):
        self._tickets: dict[str, Ticket] = {}
        self._clock = clock or (lambda: 0.0)

    def put(self, job):
        self._tickets[job.ticket_id] = job
        return job

    def get(self, ticket_id):
        return self._tickets.get(ticket_id)

    def take(self, ticket_id, workspace, hold_s):
        if hold_s <= 0:
            raise ValueError("hold_s 必须大于 0")
        job = self._tickets.get(ticket_id)
        if job is None or job.workspace != workspace or job.status in FINAL_STATES:
            return None
        now = self._clock()
        if job.status == WORKING and job.expires_at is not None and job.expires_at > now:
            return None
        job.status = WORKING
        job.tries += 1
        job.expires_at = now + hold_s
        return job

    def renew(self, ticket_id, workspace, hold_s):
        if hold_s <= 0:
            raise ValueError("hold_s 必须大于 0")
        job = self._tickets.get(ticket_id)
        if job is None or job.workspace != workspace or job.status != WORKING:
            return None
        now = self._clock()
        if job.expires_at is None or job.expires_at <= now:
            return None
        job.expires_at = now + hold_s
        return job

    def close(self, ticket_id, ok=True):
        job = self._tickets.get(ticket_id)
        if job is None:
            return None
        if job.status in FINAL_STATES:
            return job
        job.status = CLOSED if ok else REJECTED
        job.expires_at = None
        return job

    def reopen(self, workspace, ticket_id):
        job = self._tickets.get(ticket_id)
        if job is None or job.workspace != workspace or job.status != REJECTED:
            return None
        job.status = OPEN
        job.expires_at = None
        return job

    def list_tickets(self, workspace):
        return sorted(
            (job for job in self._tickets.values() if job.workspace == workspace),
            key=lambda job: job.ticket_id,
        )

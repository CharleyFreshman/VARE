from dataclasses import dataclass

PENDING = "PENDING"
HELD = "HELD"
COMMITTED = "COMMITTED"
CANCELLED = "CANCELLED"
TERMINAL = {COMMITTED, CANCELLED}


@dataclass
class Hold:
    hold_id: str
    owner: str
    key: str = ""
    status: str = PENDING
    attempts: int = 0
    expires_at: float | None = None


class ReservationTable:
    def __init__(self, clock=None):
        self._holds: dict[str, Hold] = {}
        self._clock = clock or (lambda: 0.0)

    def put(self, hold):
        self._holds[hold.hold_id] = hold
        return hold

    def get(self, hold_id):
        return self._holds.get(hold_id)

    def acquire(self, hold_id, owner, lease_s):
        hold = self._holds.get(hold_id)
        if hold is None or hold.owner != owner or hold.status in TERMINAL:
            return None
        if hold.status == HELD:
            return None
        hold.status = HELD
        hold.attempts += 1
        hold.expires_at = self._clock() + lease_s
        return hold

    def settle(self, hold_id, ok=True):
        hold = self._holds.get(hold_id)
        if hold is None:
            return None
        hold.status = COMMITTED if ok else CANCELLED
        hold.expires_at = None
        return hold

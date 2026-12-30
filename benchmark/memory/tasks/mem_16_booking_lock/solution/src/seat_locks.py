from dataclasses import dataclass

WAITING = "WAITING"
BOOKED = "BOOKED"
SOLD = "SOLD"
RELEASED = "RELEASED"
FINAL_STATES = {SOLD, RELEASED}


@dataclass
class SeatHold:
    seat_id: str
    agent: str
    request_key: str = ""
    status: str = WAITING
    tries: int = 0
    expiry: float | None = None


class SeatLocks:
    def __init__(self, clock=None):
        self._seats: dict[str, SeatHold] = {}
        self._clock = clock or (lambda: 0.0)

    def put(self, hold):
        self._seats[hold.seat_id] = hold
        return hold

    def get(self, seat_id):
        return self._seats.get(seat_id)

    def book(self, seat_id, agent, ttl_s):
        if ttl_s <= 0:
            raise ValueError("ttl_s 必须大于 0")
        hold = self._seats.get(seat_id)
        if hold is None or hold.agent != agent or hold.status in FINAL_STATES:
            return None
        now = self._clock()
        if hold.status == BOOKED and hold.expiry is not None and hold.expiry > now:
            return None
        hold.status = BOOKED
        hold.tries += 1
        hold.expiry = now + ttl_s
        return hold

    def finalize(self, seat_id, ok=True):
        hold = self._seats.get(seat_id)
        if hold is None:
            return None
        hold.status = SOLD if ok else RELEASED
        hold.expiry = None
        return hold

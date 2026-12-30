import itertools

from ticket_store import Ticket

_COUNTER = itertools.count(1)


def lodge(queue, workspace, case_ref):
    for job in queue._tickets.values():
        if job.workspace == workspace and job.case_ref == case_ref:
            return job
    job = Ticket(ticket_id=f"ticket-{next(_COUNTER)}", workspace=workspace, case_ref=case_ref)
    return queue.put(job)


def handle_once(queue, workspace, ticket_id, hold_s=30):
    job = queue.take(ticket_id, workspace, hold_s)
    if job is None:
        return None
    queue.close(ticket_id, ok=True)
    return job

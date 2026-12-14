
from dataclasses import dataclass, replace
from datetime import datetime, timezone, timedelta
QUEUED="QUEUED"; RUNNING="RUNNING"; SUCCEEDED="SUCCEEDED"; FAILED="FAILED"
TERMINAL={SUCCEEDED,FAILED}
@dataclass(frozen=True)
class Job:
    job_id:str; tenant_id:str; status:str=QUEUED; attempts:int=0; lease_expires_at:str|None=None
class Store:
    def __init__(self, now=None):
        self.jobs={}; self.now=now or (lambda: datetime.now(timezone.utc))
    def put(self,j): self.jobs[j.job_id]=j
    def claim(self,job_id,tenant_id,lease_seconds):
        j=self.jobs.get(job_id)
        if not j or j.tenant_id!=tenant_id or j.status in TERMINAL: return None
        if j.status==RUNNING and j.lease_expires_at:
            expiry=datetime.fromisoformat(j.lease_expires_at)
            if expiry > self.now():
                return None
        expiry=(self.now()+timedelta(seconds=lease_seconds)).isoformat()
        c=replace(j,status=RUNNING,attempts=j.attempts+1,lease_expires_at=expiry)
        self.jobs[job_id]=c; return c

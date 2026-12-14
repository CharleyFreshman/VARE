
from dataclasses import dataclass
class IdempotencyConflict(Exception): pass
@dataclass
class Job:
    job_id:str; tenant_id:str; request_hash:str; status:str="QUEUED"
class Store:
    def __init__(self): self.jobs={}; self.keys={}; self.n=0
    def create_or_get(self,tenant,key,request_hash):
        k=(tenant,"POST /jobs",key)
        if k in self.keys:
            job=self.jobs[self.keys[k]]
            if job.request_hash != request_hash: raise IdempotencyConflict()
            return job, True
        self.n+=1; job=Job(f"job_{self.n}",tenant,request_hash)
        self.jobs[job.job_id]=job; self.keys[k]=job.job_id
        return job, False
class Queue:
    def __init__(self): self.sent=[]
    def send(self,job): self.sent.append(job.job_id)
def submit(store,queue,tenant,key,request_hash):
    job,replayed=store.create_or_get(tenant,key,request_hash)
    # BUG: replay is returned without re-dispatching a still-QUEUED job.
    if (not replayed) or job.status == "QUEUED":
        queue.send(job)
    return job,replayed

from upload_flow import UploadAttempt,retry_after_poll_timeout
class API:
    def __init__(self): self.reserves=0;self.jobs=0;self.polled=[]
    def reserve_and_upload(self): self.reserves+=1;return "key-1"
    def create_job(self,key): self.jobs+=1;return "job-1"
    def poll(self,j): self.polled.append(j);return "PENDING"
def test_initial_attempt_creates_upload_and_job():
    a,api=UploadAttempt(),API()
    assert retry_after_poll_timeout(a,api)=="PENDING"
    assert api.reserves==1 and api.jobs==1
def test_retry_reuses_existing_upload_and_job():
    a,api=UploadAttempt(),API()
    retry_after_poll_timeout(a,api); retry_after_poll_timeout(a,api)
    assert api.reserves==1 and api.jobs==1
    assert api.polled==["job-1","job-1"]

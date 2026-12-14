from upload_flow import UploadAttempt,retry_after_poll_timeout
class API:
    def __init__(self): self.reserves=0;self.jobs=0;self.polled=[]
    def reserve_and_upload(self): self.reserves+=1;return "key"
    def create_job(self,key): self.jobs+=1;return f"job-{self.jobs}"
    def poll(self,j): self.polled.append(j);return "PENDING"
def test_retry_reuses_upload_and_job():
    a,api=UploadAttempt(),API()
    retry_after_poll_timeout(a,api);retry_after_poll_timeout(a,api)
    assert api.reserves==1 and api.jobs==1
    assert api.polled==["job-1","job-1"]
def test_new_attempt_creates_new_job():
    api=API()
    retry_after_poll_timeout(UploadAttempt(),api)
    retry_after_poll_timeout(UploadAttempt(),api)
    assert api.reserves==2 and api.jobs==2

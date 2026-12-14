class UploadAttempt:
    def __init__(self):
        self.upload_key=None
        self.job_id=None
def retry_after_poll_timeout(attempt, api):
    if attempt.upload_key is None:
        attempt.upload_key=api.reserve_and_upload()
    # BUG: creates a fresh job on every retry even when job_id is already known.
    if attempt.job_id is None:
        attempt.job_id=api.create_job(attempt.upload_key)
    return api.poll(attempt.job_id)

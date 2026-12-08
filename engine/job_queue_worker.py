from config.paths import track_used

class JobQueue:
    def __init__(self):
        track_used("engine/job_queue_worker.py")
        self._q = []

    def add(self, job: str):
        track_used("engine/job_queue_worker.py")
        if job:
            self._q.append(job)

    def pop(self):
        track_used("engine/job_queue_worker.py")
        return self._q.pop(0) if self._q else None

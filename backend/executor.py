import threading
import time 
import random
from datetime import datetime 
from typing import List
from errors import JobExecutionError 
from models import Job

class Executor:
    def __init__(self, jobs: List[Job]) -> None:
        self.jobs =jobs
    def _ts(self) -> str:
        return datetime.now().strftime("%H:%M:%S")
    def run_job(self, job: Job) -> None: 
        job.start()
        try:
            print(f"[{self._ts()}] Executing job {job.job_id} ({job.description})...")
            time.sleep(random.uniform(1, 3))
            if random.random() < 0.6: 
                raise JobExecutionError(job.job_id)
            job.execute()

            print(f"[{self._ts()}] Completed job {job.job_id}.")
        except JobExecutionError as e:
            print(f"[{self._ts()}] Error in job {e.job_id}: {e}")
        finally:
            job.end()
    def run(self) -> None:
        threads: List[threading.Thread] = []
        for job in self.jobs:
            t = threading.Thread(target=self.run_job, args=(job,))
            threads.append(t)
            t.start()
        for t in threads:
            t.join()
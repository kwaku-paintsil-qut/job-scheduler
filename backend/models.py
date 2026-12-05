from datetime import datetime
import time
import random
from errors import JobExecutionError
class Job:
    
    def __init__(self, job_id: int, description: str ) -> None: 
        self.job_id = job_id 
        self.description = description
        self.status = "pending"
        self.__logs: list[str] = []
        self.__start_time: float | None = None
        self.__end_time: float | None = None
        self.add_log("Job created")


        
    
    def execute(self) -> None:
        """Must be overridden by subclasses."""
        raise NotImplementedError("Each job must impelment its own execution logic.")

    def add_log(self, message: str) -> None:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.__logs.append(f"[{timestamp}] {message}")

    def get_logs(self) -> list[str]:
        return list(self.__logs)

    def start(self) -> None:
        self.__start_time = time.time()
        self.add_log("Job started")

    def end(self) -> None:
        self.__end_time = time.time()
        self.add_log("Job ended")

    def get_duration(self) -> float | None:
        if self.__start_time is not None and self.__end_time is not None:
            return self.__end_time - self.__start_time
        return None
    
    def mark_done(self) -> None: 
        self.status = "completed"
        self.add_log("Job marked as completed")
    
    def __repr__(self) -> str: 
        return f"<Job id={self.job_id} status={self.status}desc='{self.description}'>"

class EmailJob(Job):
    """Child class:sends an email."""
    def __init__(self, job_id: int, recipient: str) -> None:
        # super() calls parent constructor (DRY)
        super().__init__(job_id, f"Send email to {recipient}")
        self.recipient = recipient 
    def execute(self) -> None: 
        self.add_log(f"Sending email to {self.recipient}")  
        print(f"Sending email to {self.recipient}...")
        self.mark_done()
    
class DataProcessingJob(Job): 
    """Child class: processess a dataset."""
    def __init__(self, job_id: int, dataset: str) -> None: 
        super().__init__(job_id, f"Process dataset {dataset}")
        self.dataset = dataset
    def execute(self) -> None: 
        self.add_log(f"Processing dataset {self.dataset}")
        print(f"Processing dataset{self.dataset}...")
        self.mark_done()


class PriorityJob (Job):
    """Child class: represents a high-priority job."""
    def __init__(self, job_id: int, description: str, priority_level: int) -> None:
        super().__init__(job_id, description)
        self.priority_level = priority_level
    def execute(self) -> None:
        self.add_log(f"Executing high-priority job {self.job_id} with priority level {self.priority_level}...")
        self.mark_done()

class RetryableJob(Job):
    """Child class: represents a job that can be retried upon failure."""
    def __init__(self, job_id: int, description: str, max_retries: int = 3, delay: float = 1.0) -> None:
        super().__init__(job_id, description)
        self.max_retries = max_retries
        self.delay = delay

    def execute(self) -> None:
        for attempt in range(1, self.max_retries + 1):
            try:
                self.add_log(f"Attempt {attempt} of {self.max_retries} for job {self.job_id}")
                print(f"Executing job {self.job_id} (Attempt {attempt})...")
                time.sleep(random.uniform(1, 3))  # Simulate job execution time
                if random.random() < 0.2:  # ~20% simulated failure
                    raise JobExecutionError(self.job_id)
                self.mark_done()
                print(f"Job {self.job_id} completed successfully.")
                break  # Exit loop if successful
            except JobExecutionError as e:
                self.add_log(f"Error in job {e.job_id}: {e}")
                print(f"Error in job {e.job_id}: {e}")
                if attempt < self.max_retries:
                    self.add_log(f"Retrying job {self.job_id} after {self.delay} seconds...")
                    print(f"Retrying job {self.job_id} after {self.delay} seconds...")
                    time.sleep(self.delay)
                else:
                    self.add_log(f"Job {self.job_id} failed after {self.max_retries} attempts.")
                    print(f"Job {self.job_id} failed after {self.max_retries} attempts.")
                    raise JobExecutionError(self.job_id, f"Job {self.job_id} failed after {self.max_retries} attempts.") 
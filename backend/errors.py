class JobExecutionError(Exception):
        """Raised when a job fails during execution."""
        def __init__(self, job_id: int, message: str = "Job Execution Failed") -> None:
                self.job_id = job_id
                super().__init__(message)
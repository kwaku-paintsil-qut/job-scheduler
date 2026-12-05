from typing import Any, Dict
from models import Job, EmailJob, DataProcessingJob, PriorityJob, RetryableJob


class JobFactory:
    """Factory class to create Job instances based on job type."""

    _registry = {
    "email": EmailJob,
    "data_processing": DataProcessingJob,
    "priority": PriorityJob,
    "retryable": RetryableJob,
    }

    @classmethod
    def create_job(cls, job_type: str, job_id: int, **kwargs: Any) -> JobFactory:
        """Creates a job instance based on the job type."""
        job_class = cls._registry.get(job_type)
        if not job_class:
            raise ValueError(f"Unknown job type: {job_type}")
        return job_class(job_id, **kwargs)

    @classmethod
    def from_config(cls, config: Dict[str, Any]) -> JobFactory:
        """Creates a job instance from a configuration dictionary."""
        config = dict(config)  # Ensure config is a dictionary
        job_type = config.get("type")
        job_id = config.get("params", {}).get("job_id")
        return cls.create_job(job_type, **config.get("params", {}))
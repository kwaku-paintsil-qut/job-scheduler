import pytest 
from factory import JobFactory
from models import EmailJob, DataProcessingJob, PriorityJob, RetryableJob
from errors import JobExecutionError

def test_factory_creates_creates_correct_class():
    job = JobFactory.create_job("email", job_id=1, recipient="test@example.com")
    assert isinstance(job, EmailJob)

def test_factory_rejects_unknown_type():
    with pytest.raises(ValueError):
        JobFactory.create_job("sms", job_id=1)

def test_get_logs_returns_copy():
    job = JobFactory.create_job("email", job_id=1, recipient="test@example.com")
    job.get_logs().clear()
    assert len(job.get_logs()) == 1

def test_job_execution_and_status():
    job = JobFactory.create_job("data_processing", job_id=2, dataset="dataset_A")
    job.execute()
    assert job.status == "completed"
    assert len(job.get_logs()) > 0

def test_retryable_job_retries():
    job = JobFactory.create_job("retryable", job_id=3, description="Test retryable job", max_retries=3)
    try:
        job.execute()
    except JobExecutionError:
        pass
    assert len(job.get_logs()) >= 1

def test_priority_job_execution():
    job = JobFactory.create_job("priority", job_id=4, description="High priority job", priority_level=1)
    job.execute()
    assert job.status == "completed"
    assert len(job.get_logs()) > 0

def test_retryable_gives_up(monkeypatch):
    monkeypatch.setattr("models.random.random", lambda: 0.0)
    monkeypatch.setattr("models.time.sleep", lambda s: None)
    monkeypatch.setattr("models.random.uniform", lambda a, b: 0)
    job = RetryableJob(6, "test", max_retries=3)
    with pytest.raises(JobExecutionError):
        job.execute()
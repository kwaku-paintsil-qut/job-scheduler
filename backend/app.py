from models import EmailJob, DataProcessingJob, PriorityJob, RetryableJob
from task_manager import TaskManager 
from executor import Executor
from factory import JobFactory

def build_jobs():
    JOB_CONFIGS = [
        {"type": "email", "params": {"job_id": 1, "recipient": "user1@example.com"}},
        {"type": "data_processing", "params": {"job_id": 2, "dataset": "dataset_A"}},
        {"type": "email", "params": {"job_id": 3, "recipient": "admin@example.com"}},
        {"type": "data_processing", "params": {"job_id": 4, "dataset": "dataset_B"}},
        {"type": "priority", "params": {"job_id": 5, "description": "Urgent data processing", "priority_level": 1}},
        {"type": "retryable", "params": {"job_id": 6, "description": "Sync with external API", "max_retries": 3, "delay": 2.0}}
    ]
    return [JobFactory.from_config(config) for config in JOB_CONFIGS]   
    
if __name__ == "__main__":
    jobs = build_jobs()

    manager = TaskManager()
    for job in jobs:
        manager.add_job(job)
        for log in job.get_logs():
            print(log)  

    # Run priority jobs first (lower priority_level = more urgent), then the rest
    priority_jobs = sorted(
        (job for job in jobs if hasattr(job, 'priority_level')),
        key=lambda job: job.priority_level,
    )
    other_jobs = [job for job in jobs if not hasattr(job, 'priority_level')]

    Executor(priority_jobs).run()
    Executor(other_jobs).run()

    print("\n=== SUMMARY ===")
    print(f"Pending: {len(manager.get_jobs_by_status('pending'))}")
    print(f"Completed: {len(manager.get_jobs_by_status('completed'))}")
    for job in jobs:
        print(f"Job {job.job_id}: {job.get_duration():.2f}s")
    print("\n=== LOGS ===")
    for job in jobs:
        print(f"\nLogs for Job {job.job_id}:")
        for log in job.get_logs():
            print(log)


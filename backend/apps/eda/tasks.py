"""Celery tasks for asynchronous EDA execution."""
from celery import shared_task

from apps.notifications.services import create_notification

from .models import AnalysisJob, AnalysisResult
from .services import run_eda_computation


@shared_task(name="apps.eda.tasks.execute_eda_job")
def execute_eda_job(job_id: str) -> str:
    """Run an AnalysisJob asynchronously via Celery."""
    job = AnalysisJob.objects.select_related("dataset", "created_by").get(id=job_id)
    run_eda_computation(job)
    if job.created_by:
        result = AnalysisResult.objects.filter(job=job).first()
        score = result.data_quality_score if result else 0.0
        create_notification(
            user=job.created_by,
            title="EDA Analysis Completed",
            message=f"Exploratory analysis for '{job.dataset.name}' finished with quality score {score}%.",
            category="TASK",
        )
    return str(job.id)

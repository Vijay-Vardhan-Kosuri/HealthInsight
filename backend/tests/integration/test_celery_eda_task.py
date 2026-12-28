"""Integration test for Celery EDA task execution in eager mode."""
import pytest
from apps.datasets.models import UploadedDataset
from apps.eda.models import AnalysisJob
from apps.eda.tasks import execute_eda_job
from apps.notifications.models import Notification
from django.core.files.uploadedfile import SimpleUploadedFile


@pytest.mark.django_db
def test_execute_eda_job_task_completes_and_notifies(analyst_user):
    csv_file = SimpleUploadedFile("task.csv", b"age,bmi\n35,24.0\n45,27.0\n", content_type="text/csv")
    ds = UploadedDataset.objects.create(name="Task DS", file=csv_file, uploaded_by=analyst_user)
    job = AnalysisJob.objects.create(dataset=ds, created_by=analyst_user)
    execute_eda_job(str(job.id))
    job.refresh_from_db()
    assert job.status == AnalysisJob.JobStatus.COMPLETED
    assert Notification.objects.filter(user=analyst_user, category="TASK").exists()

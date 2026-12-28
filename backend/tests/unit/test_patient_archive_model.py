"""Unit tests for ArchivableModel archive and restore behavior."""
import pytest


@pytest.mark.django_db
def test_archivable_model_archive_and_restore(sample_patient):
    assert sample_patient.is_archived is False
    sample_patient.archive()
    assert sample_patient.is_archived is True
    assert sample_patient.archived_at is not None
    sample_patient.restore()
    assert sample_patient.is_archived is False
    assert sample_patient.archived_at is None

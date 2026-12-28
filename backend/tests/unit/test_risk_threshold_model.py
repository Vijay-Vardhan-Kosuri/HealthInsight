"""Unit tests for RiskThresholdConfig model."""
import pytest
from apps.risk_monitoring.models import RiskThresholdConfig


@pytest.mark.django_db
def test_risk_threshold_config_defaults(org_metro):
    cfg = RiskThresholdConfig.objects.create(organization=org_metro, disease_type="DIABETES")
    assert cfg.moderate_threshold == 0.25
    assert cfg.high_threshold == 0.50
    assert cfg.critical_threshold == 0.75

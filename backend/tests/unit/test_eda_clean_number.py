"""Unit tests for EDA numeric sanitization helper."""
import numpy as np
from apps.eda.services import _clean_number


def test_clean_number_handles_nan_inf_and_floats():
    assert _clean_number(None) is None
    assert _clean_number(np.nan) is None
    assert _clean_number(np.inf) is None
    assert _clean_number(3.1415926) == 3.1416

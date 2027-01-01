
from pathlib import Path

import pytest

from engine.pipeline import run_analysis


SAMPLE_FILE = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "samples"
    / "sample_inspections.csv"
)


@pytest.mark.parametrize(
    "parameters",
    [
        {"chainage_tolerance_m": -1.0},
        {"confidence_level": 0.0},
        {"confidence_level": 1.0},
        {"forecast_horizon_days": -30.0},
    ],
)
def test_pipeline_rejects_invalid_analysis_parameters(parameters):
    with pytest.raises((ValueError, TypeError)):
        run_analysis(
            file_path=SAMPLE_FILE,
            size_reference_mm=10.0,
            growth_reference_mm_per_year=5.0,
            **parameters,
        )

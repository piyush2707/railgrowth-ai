
"""Integration tests for the complete RailGrowth AI pipeline."""

from pathlib import Path

import pandas as pd
import pytest

from engine.pipeline import run_analysis


PROJECT_ROOT = Path(__file__).resolve().parents[2]
SAMPLE_FILE = (
    PROJECT_ROOT
    / "data"
    / "samples"
    / "sample_inspections.csv"
)


@pytest.fixture
def analysis_results():
    return run_analysis(
        file_path=SAMPLE_FILE,
        size_reference_mm=8.0,
        growth_reference_mm_per_year=16.0,
    )


def test_pipeline_returns_all_analysis_stages(analysis_results):
    assert set(analysis_results) == {
        "inspections",
        "growth",
        "uncertainty",
        "priority",
    }


def test_pipeline_processes_all_sample_inspections(analysis_results):
    assert len(analysis_results["inspections"]) == 10


def test_pipeline_matches_repeated_locations(analysis_results):
    matched = analysis_results["inspections"]

    assert "location_group_id" in matched.columns
    assert matched["location_group_id"].nunique() == 3


def test_pipeline_calculates_growth_results(analysis_results):
    growth = analysis_results["growth"]

    assert len(growth) == 3
    assert growth["growth_status"].eq("growth").all()
    assert growth["growth_rate_mm_per_year"].notna().all()


def test_pipeline_calculates_uncertainty_results(analysis_results):
    uncertainty = analysis_results["uncertainty"]

    assert len(uncertainty) == 3
    assert uncertainty["uncertainty_status"].eq("estimated").all()


def test_pipeline_produces_explainable_priority_results(
    analysis_results,
):
    priority = analysis_results["priority"]

    assert len(priority) == 3
    assert priority["priority_index"].notna().all()
    assert priority["priority_explanation"].notna().all()


def test_pipeline_preserves_inspection_measurements(analysis_results):
    inspections = analysis_results["inspections"]

    assert pd.api.types.is_datetime64_any_dtype(
        inspections["inspection_date"]
    )
    assert inspections["size_mm"].notna().all()


def test_pipeline_rejects_missing_input_file(tmp_path):
    missing_file = tmp_path / "missing.csv"

    with pytest.raises(FileNotFoundError):
        run_analysis(
            file_path=missing_file,
            size_reference_mm=8.0,
            growth_reference_mm_per_year=16.0,
        )


def test_pipeline_rejects_invalid_reference_values():
    with pytest.raises(ValueError, match="finite positive number"):
        run_analysis(
            file_path=SAMPLE_FILE,
            size_reference_mm=0,
            growth_reference_mm_per_year=16.0,
        )

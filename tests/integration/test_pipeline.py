
from pathlib import Path

import pandas as pd
import pytest

from engine.pipeline import run_analysis


SAMPLE_FILE = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "samples"
    / "sample_inspections.csv"
)


EXPECTED_OUTPUTS = {
    "inspections",
    "growth",
    "uncertainty",
    "forecasts",
    "backtest",
    "backtest_report",
    "priority",
}


def test_pipeline_returns_all_analysis_stages():
    results = run_analysis(
        file_path=SAMPLE_FILE,
        size_reference_mm=10.0,
        growth_reference_mm_per_year=5.0,
    )

    assert set(results) == EXPECTED_OUTPUTS

    assert len(results["inspections"]) == 10
    assert len(results["growth"]) == 3
    assert len(results["uncertainty"]) == 3

    assert len(results["forecasts"]) == 3
    assert (
        results["forecasts"]["forecast_status"]
        .eq("statistical_extrapolation")
        .sum()
        == 1
    )

    assert results["backtest"].empty

    report = results["backtest_report"]

    assert report["overall"]["measurement_count"] == 0
    assert (
        report["overall"]["evaluation_status"]
        == "insufficient_observations"
    )
    assert isinstance(report["by_location"], pd.DataFrame)
    assert report["by_location"].empty

    assert len(results["priority"]) == 3


def test_pipeline_does_not_modify_source_file():
    original = pd.read_csv(SAMPLE_FILE)

    run_analysis(
        file_path=SAMPLE_FILE,
        size_reference_mm=10.0,
        growth_reference_mm_per_year=5.0,
    )

    current = pd.read_csv(SAMPLE_FILE)

    pd.testing.assert_frame_equal(original, current)


def test_pipeline_rejects_missing_input_file():
    with pytest.raises(FileNotFoundError):
        run_analysis(
            file_path="missing_inspections.csv",
            size_reference_mm=10.0,
            growth_reference_mm_per_year=5.0,
        )

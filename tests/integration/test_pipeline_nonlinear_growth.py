
"""Integration tests for quadratic growth in the analysis pipeline."""

import pandas as pd

from engine.pipeline import run_analysis
from tests.integration.test_pipeline import SAMPLE_FILE


def run_sample_pipeline():
    return run_analysis(
        file_path=SAMPLE_FILE,
        size_reference_mm=10.0,
        growth_reference_mm_per_year=5.0,
    )


def test_pipeline_includes_quadratic_forecast_columns():
    results = run_sample_pipeline()
    forecasts = results["forecasts"]

    required_columns = {
        "location_group_id",
        "predicted_size_mm",
        "forecast_status",
        "quadratic_latest_size_mm",
        "quadratic_predicted_size_mm",
        "quadratic_forecast_date",
        "quadratic_coefficient_mm_per_year_squared",
        "growth_rate_at_latest_mm_per_year",
        "linear_r_squared",
        "quadratic_r_squared",
        "r_squared_improvement",
        "model_status",
    }

    assert required_columns.issubset(forecasts.columns)


def test_pipeline_preserves_linear_forecast_columns():
    results = run_sample_pipeline()
    forecasts = results["forecasts"]

    assert "predicted_size_mm" in forecasts.columns
    assert "forecast_date" in forecasts.columns
    assert "growth_rate_mm_per_day" in forecasts.columns
    assert "prediction_interval_lower_mm" in forecasts.columns
    assert "prediction_interval_upper_mm" in forecasts.columns


def test_pipeline_does_not_create_duplicate_merge_columns():
    results = run_sample_pipeline()
    forecasts = results["forecasts"]

    assert not any(
        column.endswith("_x") or column.endswith("_y")
        for column in forecasts.columns
    )

    assert forecasts.columns.is_unique


def test_quadratic_model_handles_insufficient_history():
    results = run_sample_pipeline()
    forecasts = results["forecasts"]

    insufficient = forecasts[
        forecasts["model_status"] == "insufficient_measurements"
    ]

    assert len(insufficient) == 2
    assert insufficient["quadratic_predicted_size_mm"].isna().all()


def test_quadratic_model_fits_location_with_four_measurements():
    results = run_sample_pipeline()
    forecasts = results["forecasts"]

    fitted = forecasts[
        forecasts["model_status"]
        == "quadratic_statistical_extrapolation"
    ]

    assert len(fitted) == 1

    row = fitted.iloc[0]

    assert pd.notna(row["quadratic_predicted_size_mm"])
    assert pd.notna(row["quadratic_forecast_date"])
    assert pd.notna(
        row["quadratic_coefficient_mm_per_year_squared"]
    )
    assert pd.notna(row["growth_rate_at_latest_mm_per_year"])


def test_linear_and_quadratic_forecast_dates_are_aligned():
    results = run_sample_pipeline()
    forecasts = results["forecasts"]

    fitted = forecasts[
        forecasts["model_status"]
        == "quadratic_statistical_extrapolation"
    ]

    row = fitted.iloc[0]

    assert row["forecast_date"] == row["quadratic_forecast_date"]


def test_quadratic_integration_preserves_pipeline_output_contract():
    results = run_sample_pipeline()

    assert set(results) == {
        "inspections",
        "growth",
        "uncertainty",
        "forecasts",
        "backtest",
        "backtest_report",
        "priority",
    }

    assert len(results["forecasts"]) == 3


import pandas as pd

from engine.pipeline import run_analysis

from tests.integration.test_pipeline import SAMPLE_FILE


def test_pipeline_outputs_are_dataframes():
    results = run_analysis(
        file_path=SAMPLE_FILE,
        size_reference_mm=10.0,
        growth_reference_mm_per_year=5.0,
    )

    dataframe_outputs = [
        "inspections",
        "growth",
        "uncertainty",
        "forecasts",
        "backtest",
        "priority",
    ]

    for output_name in dataframe_outputs:
        assert isinstance(results[output_name], pd.DataFrame)


def test_pipeline_growth_output_has_required_columns():
    results = run_analysis(
        file_path=SAMPLE_FILE,
        size_reference_mm=10.0,
        growth_reference_mm_per_year=5.0,
    )

    required_columns = {
        "location_group_id",
        "inspection_count",
        "valid_measurement_count",
        "growth_rate_mm_per_year",
        "growth_status",
    }

    assert required_columns.issubset(
        results["growth"].columns
    )


def test_pipeline_backtest_report_has_expected_structure():
    results = run_analysis(
        file_path=SAMPLE_FILE,
        size_reference_mm=10.0,
        growth_reference_mm_per_year=5.0,
    )

    report = results["backtest_report"]

    assert isinstance(report, dict)
    assert "overall" in report
    assert "by_location" in report
    assert isinstance(report["overall"], dict)
    assert isinstance(report["by_location"], pd.DataFrame)

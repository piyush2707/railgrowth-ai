
import pandas as pd
import pytest

from engine.prediction.backtest_report import generate_backtest_report


def sample_backtest_data():
    return pd.DataFrame(
        [
            {
                "location_group_id": "LOC-001",
                "predicted_size_mm": 2.5,
                "actual_size_mm": 2.7,
            },
            {
                "location_group_id": "LOC-001",
                "predicted_size_mm": 3.0,
                "actual_size_mm": 3.2,
            },
            {
                "location_group_id": "LOC-002",
                "predicted_size_mm": 1.8,
                "actual_size_mm": 2.0,
            },
        ]
    )


def test_report_contains_overall_and_location_metrics():
    report = generate_backtest_report(sample_backtest_data())

    assert set(report) == {"overall", "by_location"}
    assert report["overall"]["measurement_count"] == 3
    assert len(report["by_location"]) == 2


def test_overall_mae_is_calculated_correctly():
    report = generate_backtest_report(sample_backtest_data())

    assert report["overall"]["mae_mm"] == pytest.approx(
        0.2,
        abs=1e-9,
    )


def test_location_metrics_are_separated():
    report = generate_backtest_report(sample_backtest_data())

    results = report["by_location"].set_index("location_group_id")

    assert results.loc["LOC-001", "measurement_count"] == 2
    assert results.loc["LOC-002", "measurement_count"] == 1


def test_missing_forecast_pairs_are_not_counted():
    data = sample_backtest_data()
    data.loc[0, "predicted_size_mm"] = float("nan")

    report = generate_backtest_report(data)

    assert report["overall"]["measurement_count"] == 2


def test_location_without_valid_pairs_is_reported():
    data = sample_backtest_data()
    data.loc[
        data["location_group_id"] == "LOC-002",
        "predicted_size_mm",
    ] = float("nan")

    report = generate_backtest_report(data)

    results = report["by_location"].set_index("location_group_id")

    assert results.loc["LOC-002", "measurement_count"] == 0
    assert (
        results.loc["LOC-002", "evaluation_status"]
        == "insufficient_observations"
    )


def test_missing_required_column_is_rejected():
    data = sample_backtest_data().drop(columns=["actual_size_mm"])

    with pytest.raises(ValueError, match="actual_size_mm"):
        generate_backtest_report(data)


def test_missing_location_id_is_rejected():
    data = sample_backtest_data()
    data.loc[0, "location_group_id"] = None

    with pytest.raises(ValueError, match="cannot be missing"):
        generate_backtest_report(data)


def test_empty_dataframe_is_rejected():
    with pytest.raises(ValueError, match="no records"):
        generate_backtest_report(pd.DataFrame())


def test_non_dataframe_input_is_rejected():
    with pytest.raises(TypeError, match="pandas DataFrame"):
        generate_backtest_report([])


def test_invalid_measurements_are_rejected():
    data = sample_backtest_data()
    data.loc[0, "actual_size_mm"] = -1.0

    with pytest.raises(ValueError, match="cannot contain negative"):
        generate_backtest_report(data)

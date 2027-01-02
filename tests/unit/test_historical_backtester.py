
"""Tests for rolling-origin historical forecast backtesting."""

import numpy as np
import pandas as pd
import pytest

from engine.prediction import run_historical_backtest


@pytest.fixture
def historical_data():
    return pd.DataFrame({
        "location_group_id": ["LOC-001"] * 6,
        "inspection_date": pd.to_datetime([
            "2024-01-01",
            "2024-04-01",
            "2024-07-01",
            "2024-10-01",
            "2025-01-01",
            "2025-04-01",
        ]),
        "size_mm": [2.0, 2.3, 2.6, 3.0, 3.3, 3.7],
    })


def test_backtest_returns_expected_evaluation_rows(historical_data):
    result = run_historical_backtest(historical_data)

    assert len(result) == 2
    assert result["location_group_id"].eq("LOC-001").all()


def test_backtest_uses_expanding_training_windows(historical_data):
    result = run_historical_backtest(historical_data)

    assert result["training_measurement_count"].tolist() == [4, 5]


def test_backtest_preserves_actual_observations(historical_data):
    result = run_historical_backtest(historical_data)

    assert result["actual_size_mm"].tolist() == [3.3, 3.7]


def test_backtest_forecasts_are_finite(historical_data):
    result = run_historical_backtest(historical_data)

    assert np.isfinite(
        result["predicted_size_mm"].to_numpy(dtype=float)
    ).all()


def test_backtest_uses_future_evaluation_dates(historical_data):
    result = run_historical_backtest(historical_data)

    assert (
        result["evaluation_date"] > result["training_end_date"]
    ).all()


def test_backtest_returns_empty_results_for_short_history():
    data = pd.DataFrame({
        "location_group_id": ["LOC-001"] * 3,
        "inspection_date": pd.date_range(
            "2025-01-01",
            periods=3,
            freq="90D",
        ),
        "size_mm": [2.0, 2.2, 2.5],
    })

    result = run_historical_backtest(data)

    assert result.empty
    assert "predicted_size_mm" in result.columns


def test_backtest_excludes_missing_measurements():
    data = pd.DataFrame({
        "location_group_id": ["LOC-001"] * 6,
        "inspection_date": pd.date_range(
            "2025-01-01",
            periods=6,
            freq="90D",
        ),
        "size_mm": [2.0, 2.2, np.nan, 2.7, 3.0, 3.3],
    })

    result = run_historical_backtest(data)

    assert len(result) == 1
    assert result.iloc[0]["training_measurement_count"] == 4
    assert result.iloc[0]["actual_size_mm"] == pytest.approx(3.3)


def test_backtest_handles_multiple_locations(historical_data):
    second_location = historical_data.copy()
    second_location["location_group_id"] = "LOC-002"
    second_location["size_mm"] += 1.0

    combined = pd.concat(
        [historical_data, second_location],
        ignore_index=True,
    )

    result = run_historical_backtest(combined)

    assert result["location_group_id"].nunique() == 2
    assert len(result) == 4


def test_backtest_rejects_invalid_minimum_measurements(
    historical_data,
):
    with pytest.raises(ValueError, match="at least 4"):
        run_historical_backtest(
            historical_data,
            minimum_training_measurements=3,
        )


def test_backtest_rejects_invalid_confidence_level(
    historical_data,
):
    with pytest.raises(ValueError, match="Confidence level"):
        run_historical_backtest(
            historical_data,
            confidence_level=1.0,
        )


def test_backtest_rejects_negative_defect_size(historical_data):
    historical_data.loc[0, "size_mm"] = -1.0

    with pytest.raises(ValueError, match="cannot be negative"):
        run_historical_backtest(historical_data)


def test_backtest_rejects_infinite_defect_size(historical_data):
    historical_data.loc[0, "size_mm"] = np.inf

    with pytest.raises(ValueError, match="finite values"):
        run_historical_backtest(historical_data)


def test_backtest_rejects_invalid_defect_size(historical_data):
    historical_data["size_mm"] = (
        historical_data["size_mm"].astype(object)
    )
    historical_data.loc[0, "size_mm"] = "unknown"

    with pytest.raises(ValueError, match="invalid numeric values"):
        run_historical_backtest(historical_data)


def test_backtest_rejects_invalid_inspection_date(historical_data):
    historical_data["inspection_date"] = (
        historical_data["inspection_date"].astype(object)
    )
    historical_data.loc[0, "inspection_date"] = "invalid-date"

    with pytest.raises(ValueError, match="invalid values"):
        run_historical_backtest(historical_data)


def test_backtest_rejects_missing_location_id(historical_data):
    historical_data.loc[0, "location_group_id"] = None

    with pytest.raises(ValueError, match="cannot be missing"):
        run_historical_backtest(historical_data)


def test_backtest_rejects_missing_required_column(historical_data):
    historical_data = historical_data.drop(columns=["size_mm"])

    with pytest.raises(ValueError, match="Missing required columns"):
        run_historical_backtest(historical_data)


def test_backtest_rejects_non_dataframe_input():
    with pytest.raises(TypeError, match="pandas DataFrame"):
        run_historical_backtest([])


def test_backtest_rejects_empty_dataframe():
    with pytest.raises(ValueError, match="no records"):
        run_historical_backtest(pd.DataFrame())

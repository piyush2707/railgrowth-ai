
"""Tests for statistical defect growth forecasting."""

import numpy as np
import pandas as pd
import pytest

from engine.prediction import forecast_defect_growth


@pytest.fixture
def forecast_data():
    return pd.DataFrame({
        "location_group_id": ["LOC-001"] * 5,
        "inspection_date": pd.to_datetime([
            "2025-01-01",
            "2025-04-01",
            "2025-07-01",
            "2025-10-01",
            "2026-01-01",
        ]),
        "size_mm": [2.0, 2.3, 2.7, 3.0, 3.4],
    })


def test_forecast_returns_expected_location(forecast_data):
    result = forecast_defect_growth(forecast_data)

    assert len(result) == 1
    assert result.loc[0, "location_group_id"] == "LOC-001"
    assert result.loc[0, "forecast_status"] == (
        "statistical_extrapolation"
    )


def test_forecast_produces_finite_prediction(forecast_data):
    result = forecast_defect_growth(forecast_data)

    prediction = result.loc[0, "predicted_size_mm"]

    assert np.isfinite(prediction)
    assert prediction > result.loc[0, "latest_size_mm"]


def test_prediction_interval_contains_point_forecast(forecast_data):
    result = forecast_defect_growth(forecast_data)

    prediction = result.loc[0, "predicted_size_mm"]
    lower = result.loc[0, "prediction_interval_lower_mm"]
    upper = result.loc[0, "prediction_interval_upper_mm"]

    assert lower <= prediction <= upper


def test_prediction_interval_is_ordered(forecast_data):
    result = forecast_defect_growth(forecast_data)

    lower = result.loc[0, "prediction_interval_lower_mm"]
    upper = result.loc[0, "prediction_interval_upper_mm"]

    assert lower <= upper


def test_forecast_date_is_after_latest_inspection(forecast_data):
    result = forecast_defect_growth(
        forecast_data,
        forecast_horizon_days=90,
    )

    latest_date = forecast_data["inspection_date"].max()

    assert result.loc[0, "forecast_date"] > latest_date


def test_insufficient_measurements_do_not_produce_forecast(
    forecast_data,
):
    result = forecast_defect_growth(forecast_data.iloc[:3])

    assert result.loc[0, "forecast_status"] == (
        "insufficient_measurements"
    )
    assert pd.isna(result.loc[0, "predicted_size_mm"])


def test_missing_measurements_are_excluded(forecast_data):
    forecast_data.loc[0, "size_mm"] = np.nan

    result = forecast_defect_growth(forecast_data)

    assert result.loc[0, "measurement_count"] == 4
    assert result.loc[0, "forecast_status"] == (
        "statistical_extrapolation"
    )


def test_duplicate_inspection_dates_are_not_counted_twice(
    forecast_data,
):
    forecast_data.loc[4, "inspection_date"] = (
        forecast_data.loc[3, "inspection_date"]
    )

    result = forecast_defect_growth(forecast_data)

    assert result.loc[0, "measurement_count"] == 4


def test_multiple_locations_are_forecast_independently(
    forecast_data,
):
    second_location = forecast_data.copy()
    second_location["location_group_id"] = "LOC-002"
    second_location["size_mm"] += 1.0

    combined = pd.concat(
        [forecast_data, second_location],
        ignore_index=True,
    )

    result = forecast_defect_growth(combined)

    assert len(result) == 2
    assert result["location_group_id"].nunique() == 2
    assert result["forecast_status"].eq(
        "statistical_extrapolation"
    ).all()


def test_invalid_forecast_horizon_is_rejected(forecast_data):
    for horizon in (0, -10, np.inf, np.nan):
        with pytest.raises(ValueError, match="Forecast horizon"):
            forecast_defect_growth(
                forecast_data,
                forecast_horizon_days=horizon,
            )


def test_invalid_confidence_level_is_rejected(forecast_data):
    for confidence in (0, 1, -0.5, np.nan):
        with pytest.raises(ValueError, match="Confidence level"):
            forecast_defect_growth(
                forecast_data,
                confidence_level=confidence,
            )


def test_minimum_measurements_cannot_be_less_than_four(
    forecast_data,
):
    with pytest.raises(ValueError, match="at least 4"):
        forecast_defect_growth(
            forecast_data,
            minimum_measurements=3,
        )


def test_negative_defect_size_is_rejected(forecast_data):
    forecast_data.loc[0, "size_mm"] = -1.0

    with pytest.raises(ValueError, match="cannot be negative"):
        forecast_defect_growth(forecast_data)


def test_invalid_defect_size_is_rejected(forecast_data):
    forecast_data["size_mm"] = (
        forecast_data["size_mm"].astype(object)
    )
    forecast_data.loc[0, "size_mm"] = "unknown"

    with pytest.raises(ValueError, match="invalid numeric values"):
        forecast_defect_growth(forecast_data)


def test_infinite_defect_size_is_rejected(forecast_data):
    forecast_data.loc[0, "size_mm"] = np.inf

    with pytest.raises(ValueError, match="finite values"):
        forecast_defect_growth(forecast_data)


def test_invalid_inspection_date_is_rejected(forecast_data):
    forecast_data["inspection_date"] = (
        forecast_data["inspection_date"].astype(object)
    )
    forecast_data.loc[0, "inspection_date"] = "invalid-date"

    with pytest.raises(ValueError, match="invalid values"):
        forecast_defect_growth(forecast_data)


def test_missing_location_group_id_is_rejected(forecast_data):
    forecast_data.loc[0, "location_group_id"] = None

    with pytest.raises(ValueError, match="cannot be missing"):
        forecast_defect_growth(forecast_data)


def test_missing_required_column_is_rejected(forecast_data):
    forecast_data = forecast_data.drop(columns=["size_mm"])

    with pytest.raises(ValueError, match="Missing required columns"):
        forecast_defect_growth(forecast_data)


def test_non_dataframe_input_is_rejected():
    with pytest.raises(TypeError, match="pandas DataFrame"):
        forecast_defect_growth([])


def test_empty_dataframe_is_rejected():
    with pytest.raises(ValueError, match="no records"):
        forecast_defect_growth(pd.DataFrame())

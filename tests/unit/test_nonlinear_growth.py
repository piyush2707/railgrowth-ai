
"""Tests for quadratic defect-growth analysis."""

import numpy as np
import pandas as pd
import pytest

from engine.growth.nonlinear_growth import analyse_quadratic_growth


@pytest.fixture
def curved_history():
    years = np.array([0.0, 0.5, 1.0, 1.5, 2.0])
    sizes = 2.0 + 0.3 * years + 0.4 * years ** 2

    dates = (
        pd.Timestamp("2025-01-01")
        + pd.to_timedelta(years * 365.25, unit="D")
    )

    return pd.DataFrame({
        "location_group_id": ["LOC-001"] * len(years),
        "inspection_date": dates,
        "size_mm": sizes,
    })


def test_quadratic_model_detects_curved_growth(curved_history):
    result = analyse_quadratic_growth(curved_history)

    row = result.iloc[0]

    assert row["model_status"] == (
        "quadratic_statistical_extrapolation"
    )
    assert row["quadratic_coefficient_mm_per_year_squared"] == (
        pytest.approx(0.4, abs=1e-6)
    )
    assert row["quadratic_r_squared"] == pytest.approx(1.0)
    assert row["r_squared_improvement"] > 0


def test_forecast_uses_requested_horizon(curved_history):
    result = analyse_quadratic_growth(
        curved_history,
        forecast_horizon_days=90,
    )

    row = result.iloc[0]
    forecast_year = 2.0 + 90.0 / 365.25

    expected = (
        2.0
        + 0.3 * forecast_year
        + 0.4 * forecast_year ** 2
    )

    assert row["predicted_size_mm"] == pytest.approx(
        expected,
        abs=1e-6,
    )


def test_growth_rate_is_derivative_at_latest_measurement(
    curved_history,
):
    result = analyse_quadratic_growth(curved_history)

    expected_rate = 0.3 + 2.0 * 0.4 * 2.0

    assert result.iloc[0][
        "growth_rate_at_latest_mm_per_year"
    ] == pytest.approx(expected_rate, abs=1e-6)


def test_forecast_date_matches_requested_horizon(curved_history):
    result = analyse_quadratic_growth(
        curved_history,
        forecast_horizon_days=120,
    )

    expected = (
        curved_history["inspection_date"].max()
        + pd.Timedelta(days=120)
    )

    assert result.iloc[0]["forecast_date"] == expected


def test_insufficient_measurements_are_not_fitted():
    data = pd.DataFrame({
        "location_group_id": ["LOC-002"] * 3,
        "inspection_date": [
            "2025-01-01",
            "2025-04-01",
            "2025-07-01",
        ],
        "size_mm": [2.0, 2.2, 2.5],
    })

    result = analyse_quadratic_growth(data)

    assert result.iloc[0]["model_status"] == (
        "insufficient_measurements"
    )
    assert pd.isna(result.iloc[0]["predicted_size_mm"])


def test_duplicate_dates_do_not_count_as_distinct_measurements():
    data = pd.DataFrame({
        "location_group_id": ["LOC-003"] * 5,
        "inspection_date": [
            "2025-01-01",
            "2025-01-01",
            "2025-04-01",
            "2025-07-01",
            "2025-10-01",
        ],
        "size_mm": [2.0, 2.1, 2.2, 2.4, 2.7],
    })

    result = analyse_quadratic_growth(data)

    assert result.iloc[0]["measurement_count"] == 4
    assert result.iloc[0]["model_status"] == (
        "quadratic_statistical_extrapolation"
    )


def test_multiple_locations_are_analysed_independently(
    curved_history,
):
    second = pd.DataFrame({
        "location_group_id": ["LOC-002"] * 3,
        "inspection_date": [
            "2025-01-01",
            "2025-04-01",
            "2025-07-01",
        ],
        "size_mm": [1.0, 1.2, 1.4],
    })

    data = pd.concat(
        [curved_history, second],
        ignore_index=True,
    )

    result = analyse_quadratic_growth(data)

    assert len(result) == 2

    first = result.loc[
        result["location_group_id"] == "LOC-001"
    ].iloc[0]

    second_result = result.loc[
        result["location_group_id"] == "LOC-002"
    ].iloc[0]

    assert first["model_status"] == (
        "quadratic_statistical_extrapolation"
    )
    assert second_result["model_status"] == (
        "insufficient_measurements"
    )


def test_missing_sizes_are_not_treated_as_zero():
    data = pd.DataFrame({
        "location_group_id": ["LOC-004"] * 5,
        "inspection_date": [
            "2025-01-01",
            "2025-04-01",
            "2025-07-01",
            "2025-10-01",
            "2026-01-01",
        ],
        "size_mm": [2.0, None, 2.5, None, 3.0],
    })

    result = analyse_quadratic_growth(data)

    assert result.iloc[0]["measurement_count"] == 3
    assert result.iloc[0]["model_status"] == (
        "insufficient_measurements"
    )


def test_invalid_size_is_rejected():
    data = pd.DataFrame({
        "location_group_id": ["LOC-005"] * 4,
        "inspection_date": pd.date_range(
            "2025-01-01",
            periods=4,
            freq="90D",
        ),
        "size_mm": [2.0, 2.2, "invalid", 2.8],
    })

    with pytest.raises(ValueError, match="invalid numeric values"):
        analyse_quadratic_growth(data)


def test_negative_size_is_rejected():
    data = pd.DataFrame({
        "location_group_id": ["LOC-006"] * 4,
        "inspection_date": pd.date_range(
            "2025-01-01",
            periods=4,
            freq="90D",
        ),
        "size_mm": [2.0, 2.2, -0.1, 2.8],
    })

    with pytest.raises(ValueError, match="cannot be negative"):
        analyse_quadratic_growth(data)


def test_infinite_size_is_rejected():
    data = pd.DataFrame({
        "location_group_id": ["LOC-007"] * 4,
        "inspection_date": pd.date_range(
            "2025-01-01",
            periods=4,
            freq="90D",
        ),
        "size_mm": [2.0, 2.2, np.inf, 2.8],
    })

    with pytest.raises(ValueError, match="finite values"):
        analyse_quadratic_growth(data)


def test_invalid_date_is_rejected():
    data = pd.DataFrame({
        "location_group_id": ["LOC-008"] * 4,
        "inspection_date": [
            "2025-01-01",
            "2025-04-01",
            "invalid",
            "2025-10-01",
        ],
        "size_mm": [2.0, 2.2, 2.5, 2.8],
    })

    with pytest.raises(ValueError, match="invalid values"):
        analyse_quadratic_growth(data)


def test_invalid_forecast_horizon_is_rejected(curved_history):
    with pytest.raises(ValueError, match="finite positive"):
        analyse_quadratic_growth(
            curved_history,
            forecast_horizon_days=0,
        )


def test_invalid_minimum_measurements_is_rejected(curved_history):
    with pytest.raises(ValueError, match="at least 4"):
        analyse_quadratic_growth(
            curved_history,
            minimum_measurements=3,
        )


def test_missing_location_id_is_rejected():
    data = pd.DataFrame({
        "location_group_id": [None] * 4,
        "inspection_date": pd.date_range(
            "2025-01-01",
            periods=4,
            freq="90D",
        ),
        "size_mm": [2.0, 2.2, 2.5, 2.8],
    })

    with pytest.raises(ValueError, match="cannot be missing"):
        analyse_quadratic_growth(data)


def test_missing_required_column_is_rejected():
    data = pd.DataFrame({
        "location_group_id": ["LOC-009"] * 4,
        "inspection_date": pd.date_range(
            "2025-01-01",
            periods=4,
            freq="90D",
        ),
    })

    with pytest.raises(ValueError, match="Missing required columns"):
        analyse_quadratic_growth(data)


def test_empty_dataframe_is_rejected():
    with pytest.raises(ValueError, match="no records"):
        analyse_quadratic_growth(pd.DataFrame())


def test_non_dataframe_input_is_rejected():
    with pytest.raises(TypeError, match="pandas DataFrame"):
        analyse_quadratic_growth([])


def test_original_dataframe_is_not_modified(curved_history):
    original = curved_history.copy(deep=True)

    analyse_quadratic_growth(curved_history)

    pd.testing.assert_frame_equal(curved_history, original)

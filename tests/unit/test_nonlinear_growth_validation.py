"""Input-validation tests for quadratic defect-growth analysis."""

import numpy as np
import pandas as pd
import pytest

from engine.growth.nonlinear_growth import analyse_quadratic_growth


def valid_history():
    """Return a valid inspection history for validation tests."""
    origin = pd.Timestamp("2025-01-01")

    return pd.DataFrame({
        "location_group_id": ["LOC-001"] * 4,
        "inspection_date": [
            origin + pd.Timedelta(days=day)
            for day in [0, 100, 250, 400]
        ],
        "size_mm": [2.0, 2.2, 2.5, 2.9],
    })


def test_rejects_non_dataframe_input():
    with pytest.raises(
        TypeError,
        match="Inspection data must be a pandas DataFrame",
    ):
        analyse_quadratic_growth([1, 2, 3])


def test_rejects_empty_dataframe():
    with pytest.raises(
        ValueError,
        match="Inspection data contains no records",
    ):
        analyse_quadratic_growth(pd.DataFrame())


@pytest.mark.parametrize(
    "horizon",
    [
        0,
        -1,
        np.nan,
        np.inf,
        -np.inf,
        True,
        "90",
    ],
)
def test_rejects_invalid_forecast_horizon(horizon):
    with pytest.raises(
        ValueError,
        match="Forecast horizon must be a finite positive number",
    ):
        analyse_quadratic_growth(
            valid_history(),
            forecast_horizon_days=horizon,
        )


@pytest.mark.parametrize(
    "minimum",
    [
        0,
        3,
        -1,
        4.0,
        True,
    ],
)
def test_rejects_invalid_minimum_measurements(minimum):
    with pytest.raises(
        ValueError,
        match="Minimum measurements must be an integer of at least 4",
    ):
        analyse_quadratic_growth(
            valid_history(),
            minimum_measurements=minimum,
        )


@pytest.mark.parametrize(
    "missing_column",
    [
        "location_group_id",
        "inspection_date",
        "size_mm",
    ],
)
def test_rejects_missing_required_columns(missing_column):
    data = valid_history().drop(columns=[missing_column])

    with pytest.raises(
        ValueError,
        match="Missing required columns",
    ):
        analyse_quadratic_growth(data)


def test_rejects_missing_location_group_id():
    data = valid_history()
    data.loc[0, "location_group_id"] = None

    with pytest.raises(
        ValueError,
        match="Location group IDs cannot be missing",
    ):
        analyse_quadratic_growth(data)


def test_rejects_invalid_inspection_dates():
    data = valid_history()
    data.loc[0, "inspection_date"] = "not-a-date"

    with pytest.raises(
        ValueError,
        match="Inspection dates contain invalid values",
    ):
        analyse_quadratic_growth(data)


def test_rejects_non_numeric_defect_sizes():
    data = valid_history()
    data.loc[0, "size_mm"] = "invalid-size"

    with pytest.raises(
        ValueError,
        match="Defect sizes contain invalid numeric values",
    ):
        analyse_quadratic_growth(data)


@pytest.mark.parametrize(
    "invalid_size",
    [
        np.inf,
        -np.inf,
    ],
)
def test_rejects_non_finite_defect_sizes(invalid_size):
    data = valid_history()
    data.loc[0, "size_mm"] = invalid_size

    with pytest.raises(
        ValueError,
        match="Defect sizes must contain finite values",
    ):
        analyse_quadratic_growth(data)


def test_rejects_negative_defect_sizes():
    data = valid_history()
    data.loc[0, "size_mm"] = -0.5

    with pytest.raises(
        ValueError,
        match="Defect sizes cannot be negative",
    ):
        analyse_quadratic_growth(data)

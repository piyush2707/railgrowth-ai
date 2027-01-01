
"""Tests for cumulative gross-tonnage exposure calculations."""

import numpy as np
import pandas as pd
import pytest

from engine.prediction.traffic_exposure import (
    calculate_traffic_exposure,
)


@pytest.fixture
def traffic_data():
    return pd.DataFrame({
        "location_group_id": ["LOC-001"] * 4,
        "inspection_date": pd.to_datetime([
            "2025-01-01",
            "2025-04-01",
            "2025-07-01",
            "2025-10-01",
        ]),
        "cumulative_gross_tonnage": [
            100.0,
            125.0,
            160.0,
            190.0,
        ],
    })


def test_calculates_traffic_increments(traffic_data):
    result = calculate_traffic_exposure(traffic_data)

    assert result["traffic_increment_gross_tonnage"].iloc[0] != (
        result["traffic_increment_gross_tonnage"].iloc[0]
    )
    assert result["traffic_increment_gross_tonnage"].iloc[1:].tolist() == [
        25.0,
        35.0,
        30.0,
    ]


def test_preserves_original_records(traffic_data):
    result = calculate_traffic_exposure(traffic_data)

    assert len(result) == len(traffic_data)
    assert result["cumulative_gross_tonnage"].tolist() == [
        100.0,
        125.0,
        160.0,
        190.0,
    ]


def test_assigns_baseline_status(traffic_data):
    result = calculate_traffic_exposure(traffic_data)

    assert result.iloc[0]["traffic_exposure_status"] == "baseline"


def test_assigns_positive_increment_status(traffic_data):
    result = calculate_traffic_exposure(traffic_data)

    assert result.iloc[1:]["traffic_exposure_status"].eq(
        "positive_increment"
    ).all()


def test_handles_zero_increment(traffic_data):
    traffic_data.loc[1, "cumulative_gross_tonnage"] = 100.0

    result = calculate_traffic_exposure(traffic_data)

    assert result.iloc[1]["traffic_increment_gross_tonnage"] == 0.0
    assert result.iloc[1]["traffic_exposure_status"] == "no_increment"


def test_flags_decreasing_cumulative_tonnage(traffic_data):
    traffic_data.loc[2, "cumulative_gross_tonnage"] = 90.0

    result = calculate_traffic_exposure(traffic_data)

    assert result.iloc[2]["traffic_exposure_status"] == (
        "cumulative_decrease"
    )
    assert np.isnan(
        result.iloc[2]["traffic_increment_gross_tonnage"]
    )


def test_preserves_missing_tonnage(traffic_data):
    traffic_data.loc[1, "cumulative_gross_tonnage"] = np.nan

    result = calculate_traffic_exposure(traffic_data)

    assert result.iloc[1]["traffic_exposure_status"] == (
        "missing_cumulative_tonnage"
    )
    assert np.isnan(
        result.iloc[1]["traffic_increment_gross_tonnage"]
    )


def test_handles_multiple_locations(traffic_data):
    second = traffic_data.copy()
    second["location_group_id"] = "LOC-002"
    second["cumulative_gross_tonnage"] += 500.0

    combined = pd.concat(
        [traffic_data, second],
        ignore_index=True,
    )

    result = calculate_traffic_exposure(combined)

    assert result["location_group_id"].nunique() == 2
    assert len(result) == 8


def test_flags_duplicate_inspection_dates(traffic_data):
    duplicate = traffic_data.iloc[[1]].copy()
    duplicate["cumulative_gross_tonnage"] = 130.0

    combined = pd.concat(
        [traffic_data, duplicate],
        ignore_index=True,
    )

    result = calculate_traffic_exposure(combined)

    duplicate_rows = result[
        result["inspection_date"] == pd.Timestamp("2025-04-01")
    ]

    assert len(duplicate_rows) == 2
    assert duplicate_rows["traffic_exposure_status"].eq(
        "duplicate_inspection_date"
    ).all()


def test_rejects_missing_location_id(traffic_data):
    traffic_data.loc[0, "location_group_id"] = None

    with pytest.raises(ValueError, match="cannot be missing"):
        calculate_traffic_exposure(traffic_data)


def test_rejects_invalid_inspection_date(traffic_data):
    traffic_data["inspection_date"] = (
        traffic_data["inspection_date"].astype(object)
    )
    traffic_data.loc[0, "inspection_date"] = "invalid-date"

    with pytest.raises(ValueError, match="invalid values"):
        calculate_traffic_exposure(traffic_data)


def test_rejects_invalid_tonnage(traffic_data):
    traffic_data["cumulative_gross_tonnage"] = (
        traffic_data["cumulative_gross_tonnage"].astype(object)
    )
    traffic_data.loc[0, "cumulative_gross_tonnage"] = "unknown"

    with pytest.raises(ValueError, match="invalid numeric values"):
        calculate_traffic_exposure(traffic_data)


def test_rejects_negative_tonnage(traffic_data):
    traffic_data.loc[0, "cumulative_gross_tonnage"] = -1.0

    with pytest.raises(ValueError, match="cannot be negative"):
        calculate_traffic_exposure(traffic_data)


def test_rejects_missing_required_column(traffic_data):
    traffic_data = traffic_data.drop(
        columns=["cumulative_gross_tonnage"]
    )

    with pytest.raises(ValueError, match="Missing required columns"):
        calculate_traffic_exposure(traffic_data)


def test_rejects_non_dataframe_input():
    with pytest.raises(TypeError, match="pandas DataFrame"):
        calculate_traffic_exposure([])


def test_rejects_empty_dataframe():
    with pytest.raises(ValueError, match="no records"):
        calculate_traffic_exposure(pd.DataFrame())

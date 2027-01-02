
"""Tests for traffic-normalized defect growth analysis."""

import numpy as np
import pandas as pd
import pytest

from engine.growth.traffic_normalized_growth import (
    analyse_traffic_normalized_growth,
)


@pytest.fixture
def growth_data():
    return pd.DataFrame({
        "location_group_id": ["LOC-001"] * 4,
        "inspection_date": [
            "2025-01-01",
            "2025-04-01",
            "2025-07-01",
            "2025-10-01",
        ],
        "size_mm": [2.0, 2.3, 2.7, 3.0],
        "cumulative_gross_tonnage": [
            100.0,
            125.0,
            160.0,
            190.0,
        ],
    })


def test_calculates_growth_per_traffic_unit(growth_data):
    result = analyse_traffic_normalized_growth(growth_data)

    assert len(result) == 1
    assert result.iloc[0]["observed_change_mm"] == pytest.approx(1.0)
    assert result.iloc[0]["traffic_exposure_change"] == pytest.approx(90.0)
    assert result.iloc[0]["growth_per_traffic_unit"] == pytest.approx(
        1.0 / 90.0
    )
    assert result.iloc[0]["traffic_growth_status"] == (
        "descriptive_ratio"
    )


def test_sorts_records_by_inspection_date(growth_data):
    shuffled = growth_data.iloc[::-1].reset_index(drop=True)

    result = analyse_traffic_normalized_growth(shuffled)

    assert result.iloc[0]["initial_size_mm"] == pytest.approx(2.0)
    assert result.iloc[0]["latest_size_mm"] == pytest.approx(3.0)


def test_handles_zero_traffic_exposure(growth_data):
    growth_data["cumulative_gross_tonnage"] = 100.0

    result = analyse_traffic_normalized_growth(growth_data)

    assert result.iloc[0]["traffic_growth_status"] == (
        "zero_traffic_exposure"
    )
    assert np.isnan(result.iloc[0]["growth_per_traffic_unit"])


def test_flags_decreasing_cumulative_tonnage(growth_data):
    growth_data.loc[3, "cumulative_gross_tonnage"] = 90.0

    result = analyse_traffic_normalized_growth(growth_data)

    assert result.iloc[0]["traffic_growth_status"] == (
        "cumulative_decrease"
    )
    assert np.isnan(result.iloc[0]["growth_per_traffic_unit"])


def test_handles_insufficient_measurements(growth_data):
    growth_data = growth_data.iloc[:1].copy()

    result = analyse_traffic_normalized_growth(growth_data)

    assert result.iloc[0]["traffic_growth_status"] == (
        "insufficient_measurements"
    )
    assert np.isnan(result.iloc[0]["growth_per_traffic_unit"])


def test_flags_duplicate_inspection_dates(growth_data):
    growth_data.loc[1, "inspection_date"] = (
        growth_data.loc[0, "inspection_date"]
    )

    result = analyse_traffic_normalized_growth(growth_data)

    assert result.iloc[0]["traffic_growth_status"] == (
        "duplicate_inspection_date"
    )


def test_preserves_missing_measurements(growth_data):
    growth_data.loc[1, "size_mm"] = np.nan

    result = analyse_traffic_normalized_growth(growth_data)

    assert result.iloc[0]["traffic_growth_status"] == (
        "descriptive_ratio"
    )
    assert result.iloc[0]["observed_change_mm"] == pytest.approx(1.0)


def test_rejects_invalid_size(growth_data):
    growth_data["size_mm"] = growth_data["size_mm"].astype(object)
    growth_data.loc[1, "size_mm"] = "invalid"

    with pytest.raises(ValueError, match="invalid numeric values"):
        analyse_traffic_normalized_growth(growth_data)


def test_rejects_negative_size(growth_data):
    growth_data.loc[1, "size_mm"] = -1.0

    with pytest.raises(ValueError, match="cannot be negative"):
        analyse_traffic_normalized_growth(growth_data)


def test_rejects_invalid_traffic_value(growth_data):
    growth_data["cumulative_gross_tonnage"] = (
        growth_data["cumulative_gross_tonnage"].astype(object)
    )
    growth_data.loc[1, "cumulative_gross_tonnage"] = "unknown"

    with pytest.raises(ValueError, match="invalid numeric values"):
        analyse_traffic_normalized_growth(growth_data)


def test_rejects_missing_required_column(growth_data):
    growth_data = growth_data.drop(columns=["size_mm"])

    with pytest.raises(ValueError, match="Missing required columns"):
        analyse_traffic_normalized_growth(growth_data)


def test_rejects_non_dataframe_input():
    with pytest.raises(TypeError, match="pandas DataFrame"):
        analyse_traffic_normalized_growth([])


def test_rejects_empty_dataframe():
    with pytest.raises(ValueError, match="no records"):
        analyse_traffic_normalized_growth(pd.DataFrame())

def test_flags_intermediate_cumulative_tonnage_decrease(growth_data):
    growth_data["cumulative_gross_tonnage"] = [
        100.0,
        140.0,
        130.0,
        190.0,
    ]

    result = analyse_traffic_normalized_growth(growth_data)

    assert result.iloc[0]["traffic_growth_status"] == (
        "cumulative_decrease"
    )
    assert np.isnan(result.iloc[0]["growth_per_traffic_unit"])

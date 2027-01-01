
"""Tests for defect growth uncertainty estimation."""

import numpy as np
import pandas as pd
import pytest

from engine.uncertainty.growth_uncertainty import (
    estimate_growth_uncertainty,
)


@pytest.fixture
def inspection_history():
    return pd.DataFrame({
        "location_group_id": [
            "LOC-000001",
            "LOC-000001",
            "LOC-000001",
            "LOC-000001",
            "LOC-000002",
            "LOC-000002",
        ],
        "inspection_date": [
            "2025-01-01",
            "2025-04-01",
            "2025-07-01",
            "2025-10-01",
            "2025-01-01",
            "2025-04-01",
        ],
        "size_mm": [
            2.0,
            2.3,
            2.7,
            3.1,
            1.5,
            1.8,
        ],
    })


def test_uncertainty_analysis_returns_all_groups(inspection_history):
    result = estimate_growth_uncertainty(inspection_history)

    assert len(result) == 2


def test_confidence_interval_is_calculated(inspection_history):
    result = estimate_growth_uncertainty(inspection_history)

    growth = result.loc[
        result["location_group_id"] == "LOC-000001"
    ].iloc[0]

    assert growth["uncertainty_status"] == "estimated"
    assert growth["confidence_interval_lower"] <= (
        growth["estimated_growth_rate_mm_per_day"]
    )
    assert growth["confidence_interval_upper"] >= (
        growth["estimated_growth_rate_mm_per_day"]
    )


def test_confidence_interval_contains_slope(inspection_history):
    result = estimate_growth_uncertainty(inspection_history)

    row = result.loc[
        result["location_group_id"] == "LOC-000001"
    ].iloc[0]

    assert (
        row["confidence_interval_lower"]
        <= row["estimated_growth_rate_mm_per_day"]
        <= row["confidence_interval_upper"]
    )


def test_two_measurements_are_insufficient():
    data = pd.DataFrame({
        "location_group_id": ["LOC-000003", "LOC-000003"],
        "inspection_date": ["2025-01-01", "2025-04-01"],
        "size_mm": [2.0, 2.5],
    })

    result = estimate_growth_uncertainty(data)

    assert result.iloc[0]["uncertainty_status"] == (
        "insufficient_measurements"
    )
    assert np.isnan(
        result.iloc[0]["estimated_growth_rate_mm_per_day"]
    )


def test_duplicate_dates_do_not_count_as_independent_measurements():
    data = pd.DataFrame({
        "location_group_id": [
            "LOC-000004",
            "LOC-000004",
            "LOC-000004",
        ],
        "inspection_date": [
            "2025-01-01",
            "2025-01-01",
            "2025-04-01",
        ],
        "size_mm": [2.0, 2.1, 2.5],
    })

    result = estimate_growth_uncertainty(data)

    assert result.iloc[0]["measurement_count"] == 2
    assert result.iloc[0]["uncertainty_status"] == (
        "insufficient_measurements"
    )


def test_missing_measurements_are_ignored():
    data = pd.DataFrame({
        "location_group_id": [
            "LOC-000005",
            "LOC-000005",
            "LOC-000005",
            "LOC-000005",
        ],
        "inspection_date": [
            "2025-01-01",
            "2025-04-01",
            "2025-07-01",
            "2025-10-01",
        ],
        "size_mm": [2.0, None, 2.8, 3.2],
    })

    result = estimate_growth_uncertainty(data)

    assert result.iloc[0]["measurement_count"] == 3
    assert result.iloc[0]["uncertainty_status"] == "estimated"


def test_invalid_confidence_level_is_rejected(inspection_history):
    with pytest.raises(ValueError, match="between 0 and 1"):
        estimate_growth_uncertainty(
            inspection_history,
            confidence_level=1.5,
        )


def test_zero_confidence_level_is_rejected(inspection_history):
    with pytest.raises(ValueError, match="between 0 and 1"):
        estimate_growth_uncertainty(
            inspection_history,
            confidence_level=0,
        )


def test_invalid_size_is_rejected():
    data = pd.DataFrame({
        "location_group_id": ["LOC-000006", "LOC-000006"],
        "inspection_date": ["2025-01-01", "2025-04-01"],
        "size_mm": [2.0, "invalid"],
    })

    with pytest.raises(ValueError, match="invalid numeric values"):
        estimate_growth_uncertainty(data)


def test_negative_size_is_rejected():
    data = pd.DataFrame({
        "location_group_id": ["LOC-000007", "LOC-000007"],
        "inspection_date": ["2025-01-01", "2025-04-01"],
        "size_mm": [2.0, -1.0],
    })

    with pytest.raises(ValueError, match="cannot be negative"):
        estimate_growth_uncertainty(data)


def test_invalid_date_is_rejected():
    data = pd.DataFrame({
        "location_group_id": ["LOC-000008", "LOC-000008"],
        "inspection_date": ["2025-01-01", "invalid"],
        "size_mm": [2.0, 2.5],
    })

    with pytest.raises(ValueError, match="invalid values"):
        estimate_growth_uncertainty(data)


def test_original_data_is_not_modified(inspection_history):
    original = inspection_history.copy(deep=True)

    estimate_growth_uncertainty(inspection_history)

    pd.testing.assert_frame_equal(inspection_history, original)


def test_empty_dataframe_is_rejected():
    with pytest.raises(ValueError, match="no records"):
        estimate_growth_uncertainty(pd.DataFrame())


def test_non_dataframe_input_is_rejected():
    with pytest.raises(TypeError, match="pandas DataFrame"):
        estimate_growth_uncertainty([])


def test_missing_required_column_is_rejected():
    data = pd.DataFrame({
        "location_group_id": ["LOC-000009"],
        "inspection_date": ["2025-01-01"],
    })

    with pytest.raises(ValueError, match="Missing required columns"):
        estimate_growth_uncertainty(data)

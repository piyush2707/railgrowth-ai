
"""Tests for historical defect growth analysis."""

import numpy as np
import pandas as pd
import pytest

from engine.growth.growth_analyzer import analyse_defect_growth


@pytest.fixture
def inspection_history():
    return pd.DataFrame({
        "location_group_id": [
            "LOC-000001",
            "LOC-000001",
            "LOC-000001",
            "LOC-000002",
            "LOC-000002",
        ],
        "inspection_date": [
            "2025-01-15",
            "2025-04-15",
            "2025-07-15",
            "2025-01-15",
            "2025-04-15",
        ],
        "size_mm": [
            2.1,
            2.4,
            2.9,
            3.0,
            2.8,
        ],
    })


def test_growth_analysis_returns_expected_groups(inspection_history):
    result = analyse_defect_growth(inspection_history)

    assert len(result) == 2
    assert set(result["location_group_id"]) == {
        "LOC-000001",
        "LOC-000002",
    }


def test_increasing_defect_size_is_identified(inspection_history):
    result = analyse_defect_growth(inspection_history)

    growth = result.loc[
        result["location_group_id"] == "LOC-000001"
    ].iloc[0]

    assert growth["initial_size_mm"] == pytest.approx(2.1)
    assert growth["latest_size_mm"] == pytest.approx(2.9)
    assert growth["observed_change_mm"] == pytest.approx(0.8)
    assert growth["growth_rate_mm_per_day"] > 0
    assert growth["growth_status"] == "growth"


def test_decreasing_measurement_is_identified(inspection_history):
    result = analyse_defect_growth(inspection_history)

    decrease = result.loc[
        result["location_group_id"] == "LOC-000002"
    ].iloc[0]

    assert decrease["observed_change_mm"] == pytest.approx(-0.2)
    assert decrease["growth_status"] == "decrease"


def test_unchanged_measurements_are_identified():
    data = pd.DataFrame({
        "location_group_id": ["LOC-000003", "LOC-000003"],
        "inspection_date": ["2025-01-01", "2025-04-01"],
        "size_mm": [2.5, 2.5],
    })

    result = analyse_defect_growth(data)

    assert result.iloc[0]["growth_status"] == "no_observed_change"
    assert result.iloc[0]["growth_rate_mm_per_day"] == 0


def test_single_measurement_has_insufficient_status():
    data = pd.DataFrame({
        "location_group_id": ["LOC-000004"],
        "inspection_date": ["2025-01-01"],
        "size_mm": [2.5],
    })

    result = analyse_defect_growth(data)

    assert result.iloc[0]["growth_status"] == (
        "insufficient_measurements"
    )
    assert pd.isna(result.iloc[0]["growth_rate_mm_per_day"])


def test_missing_measurements_are_not_treated_as_zero():
    data = pd.DataFrame({
        "location_group_id": [
            "LOC-000005",
            "LOC-000005",
            "LOC-000005",
        ],
        "inspection_date": [
            "2025-01-01",
            "2025-04-01",
            "2025-07-01",
        ],
        "size_mm": [2.0, None, 3.0],
    })

    result = analyse_defect_growth(data)

    assert result.iloc[0]["valid_measurement_count"] == 2
    assert result.iloc[0]["observed_change_mm"] == pytest.approx(1.0)


def test_invalid_size_value_is_rejected():
    data = pd.DataFrame({
        "location_group_id": ["LOC-000006", "LOC-000006"],
        "inspection_date": ["2025-01-01", "2025-04-01"],
        "size_mm": [2.0, "invalid"],
    })

    with pytest.raises(ValueError, match="invalid numeric values"):
        analyse_defect_growth(data)


def test_negative_size_is_rejected():
    data = pd.DataFrame({
        "location_group_id": ["LOC-000007", "LOC-000007"],
        "inspection_date": ["2025-01-01", "2025-04-01"],
        "size_mm": [2.0, -1.0],
    })

    with pytest.raises(ValueError, match="cannot be negative"):
        analyse_defect_growth(data)


def test_infinite_size_is_rejected():
    data = pd.DataFrame({
        "location_group_id": ["LOC-000011", "LOC-000011"],
        "inspection_date": ["2025-01-01", "2025-04-01"],
        "size_mm": [2.0, np.inf],
    })

    with pytest.raises(ValueError, match="finite values"):
        analyse_defect_growth(data)


def test_invalid_inspection_date_is_rejected():
    data = pd.DataFrame({
        "location_group_id": ["LOC-000008", "LOC-000008"],
        "inspection_date": ["2025-01-01", "invalid"],
        "size_mm": [2.0, 2.5],
    })

    with pytest.raises(ValueError, match="invalid values"):
        analyse_defect_growth(data)


def test_missing_location_group_is_rejected():
    data = pd.DataFrame({
        "location_group_id": ["LOC-000009", None],
        "inspection_date": ["2025-01-01", "2025-04-01"],
        "size_mm": [2.0, 2.5],
    })

    with pytest.raises(ValueError, match="cannot be missing"):
        analyse_defect_growth(data)


def test_original_data_is_not_modified(inspection_history):
    original = inspection_history.copy(deep=True)

    analyse_defect_growth(inspection_history)

    pd.testing.assert_frame_equal(inspection_history, original)


def test_empty_dataframe_is_rejected():
    with pytest.raises(ValueError, match="no records"):
        analyse_defect_growth(pd.DataFrame())


def test_non_dataframe_input_is_rejected():
    with pytest.raises(TypeError, match="pandas DataFrame"):
        analyse_defect_growth([])


def test_growth_rate_uses_actual_elapsed_time():
    data = pd.DataFrame({
        "location_group_id": ["LOC-000010", "LOC-000010"],
        "inspection_date": ["2025-01-01", "2025-01-11"],
        "size_mm": [2.0, 3.0],
    })

    result = analyse_defect_growth(data)

    assert result.iloc[0]["elapsed_days"] == pytest.approx(10)
    assert result.iloc[0]["growth_rate_mm_per_day"] == pytest.approx(0.1)

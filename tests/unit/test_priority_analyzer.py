
"""Tests for the maintenance priority screening index."""

import numpy as np
import pandas as pd
import pytest

from engine.risk.priority_analyzer import calculate_priority_index


@pytest.fixture
def inspection_results():
    return pd.DataFrame({
        "location_group_id": ["LOC-001", "LOC-002", "LOC-003"],
        "latest_size_mm": [4.0, 2.0, 12.0],
        "growth_rate_mm_per_year": [2.0, 4.0, 8.0],
    })


def test_priority_index_is_calculated_correctly(inspection_results):
    result = calculate_priority_index(
        inspection_results,
        size_reference_mm=10.0,
        growth_reference_mm_per_year=10.0,
    )

    assert result.loc[0, "priority_index"] == pytest.approx(30.0)
    assert result.loc[1, "priority_index"] == pytest.approx(30.0)
    assert result.loc[2, "priority_index"] == pytest.approx(100.0)


def test_components_are_normalised_and_capped(inspection_results):
    result = calculate_priority_index(
        inspection_results,
        size_reference_mm=10.0,
        growth_reference_mm_per_year=5.0,
    )

    assert result.loc[2, "size_component"] == 1.0
    assert result.loc[2, "growth_component"] == 1.0


def test_negative_growth_is_clipped_to_zero():
    data = pd.DataFrame({
        "location_group_id": ["LOC-004"],
        "latest_size_mm": [2.0],
        "growth_rate_mm_per_year": [-1.0],
    })

    result = calculate_priority_index(data, 10.0, 5.0)

    assert result.loc[0, "growth_component"] == 0.0
    assert result.loc[0, "priority_index"] == pytest.approx(10.0)


def test_missing_measurement_produces_insufficient_status():
    data = pd.DataFrame({
        "location_group_id": ["LOC-005"],
        "latest_size_mm": [2.0],
        "growth_rate_mm_per_year": [np.nan],
    })

    result = calculate_priority_index(data, 10.0, 5.0)

    assert pd.isna(result.loc[0, "priority_index"])
    assert result.loc[0, "priority_status"] == "insufficient_data"


def test_complete_measurements_receive_available_status(
    inspection_results,
):
    result = calculate_priority_index(
        inspection_results,
        10.0,
        5.0,
    )

    assert result["priority_status"].eq(
        "screening_index_available"
    ).all()


def test_original_input_is_not_modified(inspection_results):
    original = inspection_results.copy(deep=True)

    calculate_priority_index(inspection_results, 10.0, 5.0)

    pd.testing.assert_frame_equal(inspection_results, original)


@pytest.mark.parametrize(
    ("size_reference", "growth_reference"),
    [
        (0.0, 5.0),
        (-1.0, 5.0),
        (10.0, 0.0),
        (10.0, -2.0),
        (np.nan, 5.0),
        (10.0, np.inf),
        (True, 5.0),
    ],
)
def test_invalid_reference_values_are_rejected(
    inspection_results,
    size_reference,
    growth_reference,
):
    with pytest.raises(ValueError, match="finite positive number"):
        calculate_priority_index(
            inspection_results,
            size_reference,
            growth_reference,
        )


def test_negative_defect_size_is_rejected():
    data = pd.DataFrame({
        "location_group_id": ["LOC-006"],
        "latest_size_mm": [-1.0],
        "growth_rate_mm_per_year": [1.0],
    })

    with pytest.raises(ValueError, match="cannot be negative"):
        calculate_priority_index(data, 10.0, 5.0)


def test_invalid_numeric_measurement_is_rejected():
    data = pd.DataFrame({
        "location_group_id": ["LOC-007"],
        "latest_size_mm": ["unknown"],
        "growth_rate_mm_per_year": [1.0],
    })

    with pytest.raises(ValueError, match="invalid numeric values"):
        calculate_priority_index(data, 10.0, 5.0)


def test_infinite_measurement_is_rejected():
    data = pd.DataFrame({
        "location_group_id": ["LOC-008"],
        "latest_size_mm": [np.inf],
        "growth_rate_mm_per_year": [1.0],
    })

    with pytest.raises(ValueError, match="finite values"):
        calculate_priority_index(data, 10.0, 5.0)


def test_missing_location_id_is_rejected():
    data = pd.DataFrame({
        "location_group_id": [None],
        "latest_size_mm": [2.0],
        "growth_rate_mm_per_year": [1.0],
    })

    with pytest.raises(ValueError, match="cannot be missing"):
        calculate_priority_index(data, 10.0, 5.0)


def test_duplicate_location_ids_are_rejected():
    data = pd.DataFrame({
        "location_group_id": ["LOC-001", "LOC-001"],
        "latest_size_mm": [2.0, 3.0],
        "growth_rate_mm_per_year": [1.0, 2.0],
    })

    with pytest.raises(ValueError, match="must be unique"):
        calculate_priority_index(data, 10.0, 5.0)


def test_missing_required_column_is_rejected():
    data = pd.DataFrame({
        "location_group_id": ["LOC-009"],
        "latest_size_mm": [2.0],
    })

    with pytest.raises(ValueError, match="Missing required columns"):
        calculate_priority_index(data, 10.0, 5.0)


def test_empty_input_is_rejected():
    with pytest.raises(ValueError, match="no records"):
        calculate_priority_index(pd.DataFrame(), 10.0, 5.0)


def test_non_dataframe_input_is_rejected():
    with pytest.raises(TypeError, match="pandas DataFrame"):
        calculate_priority_index([], 10.0, 5.0)

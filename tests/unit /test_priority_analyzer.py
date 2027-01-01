
"""Tests for transparent maintenance priority analysis."""

import numpy as np
import pandas as pd
import pytest

from engine.risk.priority_analyzer import calculate_priority_index


@pytest.fixture
def risk_data():
    return pd.DataFrame({
        "location_group_id": [
            "LOC-000001",
            "LOC-000002",
            "LOC-000003",
        ],
        "latest_size_mm": [4.0, 2.0, 3.0],
        "growth_rate_mm_per_year": [8.0, 2.0, 5.0],
    })


def test_priority_index_is_calculated(risk_data):
    result = calculate_priority_index(
        risk_data,
        size_reference_mm=8.0,
        growth_reference_mm_per_year=16.0,
    )

    assert result["priority_index"].notna().all()
    assert result["priority_status"].eq(
        "screening_index_available"
    ).all()


def test_priority_index_uses_documented_normalisation(risk_data):
    result = calculate_priority_index(
        risk_data,
        size_reference_mm=8.0,
        growth_reference_mm_per_year=16.0,
    )

    first = result.iloc[0]

    assert first["size_component"] == pytest.approx(0.5)
    assert first["growth_component"] == pytest.approx(0.5)
    assert first["priority_index"] == pytest.approx(50.0)


def test_higher_inputs_produce_higher_screening_index():
    data = pd.DataFrame({
        "location_group_id": ["LOW", "HIGH"],
        "latest_size_mm": [1.0, 7.0],
        "growth_rate_mm_per_year": [1.0, 14.0],
    })

    result = calculate_priority_index(
        data,
        size_reference_mm=8.0,
        growth_reference_mm_per_year=16.0,
    )

    assert (
        result.loc[1, "priority_index"]
        > result.loc[0, "priority_index"]
    )


def test_components_are_capped_at_one():
    data = pd.DataFrame({
        "location_group_id": ["LOC-000004"],
        "latest_size_mm": [20.0],
        "growth_rate_mm_per_year": [40.0],
    })

    result = calculate_priority_index(
        data,
        size_reference_mm=8.0,
        growth_reference_mm_per_year=16.0,
    )

    assert result.iloc[0]["size_component"] == 1.0
    assert result.iloc[0]["growth_component"] == 1.0
    assert result.iloc[0]["priority_index"] == 100.0


def test_missing_measurement_produces_insufficient_status():
    data = pd.DataFrame({
        "location_group_id": ["LOC-000005"],
        "latest_size_mm": [2.5],
        "growth_rate_mm_per_year": [np.nan],
    })

    result = calculate_priority_index(
        data,
        size_reference_mm=8.0,
        growth_reference_mm_per_year=16.0,
    )

    assert pd.isna(result.iloc[0]["priority_index"])
    assert result.iloc[0]["priority_status"] == "insufficient_data"


def test_negative_growth_does_not_increase_priority():
    data = pd.DataFrame({
        "location_group_id": ["LOC-000006"],
        "latest_size_mm": [4.0],
        "growth_rate_mm_per_year": [-2.0],
    })

    result = calculate_priority_index(
        data,
        size_reference_mm=8.0,
        growth_reference_mm_per_year=16.0,
    )

    assert result.iloc[0]["growth_component"] == 0.0
    assert result.iloc[0]["priority_index"] == pytest.approx(25.0)


def test_negative_defect_size_is_rejected():
    data = pd.DataFrame({
        "location_group_id": ["LOC-000007"],
        "latest_size_mm": [-1.0],
        "growth_rate_mm_per_year": [2.0],
    })

    with pytest.raises(ValueError, match="cannot be negative"):
        calculate_priority_index(
            data,
            size_reference_mm=8.0,
            growth_reference_mm_per_year=16.0,
        )


def test_non_finite_measurements_are_rejected():
    data = pd.DataFrame({
        "location_group_id": ["LOC-000008"],
        "latest_size_mm": [np.inf],
        "growth_rate_mm_per_year": [2.0],
    })

    with pytest.raises(ValueError, match="finite values"):
        calculate_priority_index(
            data,
            size_reference_mm=8.0,
            growth_reference_mm_per_year=16.0,
        )


def test_zero_reference_value_is_rejected(risk_data):
    with pytest.raises(ValueError, match="finite positive number"):
        calculate_priority_index(
            risk_data,
            size_reference_mm=0,
            growth_reference_mm_per_year=16.0,
        )


def test_invalid_reference_value_is_rejected(risk_data):
    with pytest.raises(ValueError, match="finite positive number"):
        calculate_priority_index(
            risk_data,
            size_reference_mm=8.0,
            growth_reference_mm_per_year=np.inf,
        )


def test_duplicate_location_groups_are_rejected():
    data = pd.DataFrame({
        "location_group_id": ["LOC-000009", "LOC-000009"],
        "latest_size_mm": [2.0, 3.0],
        "growth_rate_mm_per_year": [1.0, 2.0],
    })

    with pytest.raises(ValueError, match="must be unique"):
        calculate_priority_index(
            data,
            size_reference_mm=8.0,
            growth_reference_mm_per_year=16.0,
        )


def test_missing_location_group_is_rejected():
    data = pd.DataFrame({
        "location_group_id": [None],
        "latest_size_mm": [2.0],
        "growth_rate_mm_per_year": [1.0],
    })

    with pytest.raises(ValueError, match="cannot be missing"):
        calculate_priority_index(
            data,
            size_reference_mm=8.0,
            growth_reference_mm_per_year=16.0,
        )


def test_missing_required_column_is_rejected():
    data = pd.DataFrame({
        "location_group_id": ["LOC-000010"],
        "latest_size_mm": [2.0],
    })

    with pytest.raises(ValueError, match="Missing required columns"):
        calculate_priority_index(
            data,
            size_reference_mm=8.0,
            growth_reference_mm_per_year=16.0,
        )


def test_original_data_is_not_modified(risk_data):
    original = risk_data.copy(deep=True)

    calculate_priority_index(
        risk_data,
        size_reference_mm=8.0,
        growth_reference_mm_per_year=16.0,
    )

    pd.testing.assert_frame_equal(risk_data, original)


def test_empty_input_is_rejected():
    with pytest.raises(ValueError, match="no records"):
        calculate_priority_index(
            pd.DataFrame(),
            size_reference_mm=8.0,
            growth_reference_mm_per_year=16.0,
        )


def test_non_dataframe_input_is_rejected():
    with pytest.raises(TypeError, match="pandas DataFrame"):
        calculate_priority_index(
            [],
            size_reference_mm=8.0,
            growth_reference_mm_per_year=16.0,
        )

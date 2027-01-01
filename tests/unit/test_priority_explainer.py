
"""Tests for maintenance priority score explanations."""

import numpy as np
import pandas as pd
import pytest

from engine.explainability.priority_explainer import (
    explain_priority_results,
)


@pytest.fixture
def priority_results():
    return pd.DataFrame({
        "location_group_id": [
            "LOC-000001",
            "LOC-000002",
            "LOC-000003",
        ],
        "size_component": [0.8, 0.2, 0.5],
        "growth_component": [0.4, 0.9, 0.5],
        "priority_index": [60.0, 55.0, 50.0],
        "priority_status": [
            "screening_index_available",
            "screening_index_available",
            "screening_index_available",
        ],
    })


def test_explanations_are_generated(priority_results):
    result = explain_priority_results(priority_results)

    assert result["priority_explanation"].notna().all()
    assert result["priority_explanation"].str.len().gt(0).all()


def test_size_and_growth_contributions_are_calculated(
    priority_results,
):
    result = explain_priority_results(priority_results)

    first = result.iloc[0]

    assert first["size_contribution_points"] == pytest.approx(40.0)
    assert first["growth_contribution_points"] == pytest.approx(20.0)


def test_larger_size_component_is_identified(priority_results):
    result = explain_priority_results(priority_results)

    explanation = result.iloc[0]["priority_explanation"]

    assert "measured defect size" in explanation


def test_larger_growth_component_is_identified(priority_results):
    result = explain_priority_results(priority_results)

    explanation = result.iloc[1]["priority_explanation"]

    assert "observed growth rate" in explanation


def test_equal_components_are_identified(priority_results):
    result = explain_priority_results(priority_results)

    explanation = result.iloc[2]["priority_explanation"]

    assert "equally" in explanation


def test_insufficient_data_receives_clear_explanation():
    data = pd.DataFrame({
        "location_group_id": ["LOC-000004"],
        "size_component": [np.nan],
        "growth_component": [np.nan],
        "priority_index": [np.nan],
        "priority_status": ["insufficient_data"],
    })

    result = explain_priority_results(data)

    assert "Insufficient measurement data" in (
        result.iloc[0]["priority_explanation"]
    )


def test_original_data_is_not_modified(priority_results):
    original = priority_results.copy(deep=True)

    explain_priority_results(priority_results)

    pd.testing.assert_frame_equal(priority_results, original)


def test_missing_location_group_is_rejected(priority_results):
    priority_results.loc[0, "location_group_id"] = None

    with pytest.raises(ValueError, match="cannot be missing"):
        explain_priority_results(priority_results)


def test_duplicate_location_groups_are_rejected(priority_results):
    priority_results.loc[1, "location_group_id"] = "LOC-000001"

    with pytest.raises(ValueError, match="must be unique"):
        explain_priority_results(priority_results)


def test_invalid_component_is_rejected(priority_results):
    priority_results["size_component"] = (
        priority_results["size_component"].astype(object)
    )
    priority_results.loc[0, "size_component"] = "unknown"

    with pytest.raises(ValueError, match="invalid numeric values"):
        explain_priority_results(priority_results)


def test_infinite_component_is_rejected(priority_results):
    priority_results.loc[0, "growth_component"] = np.inf

    with pytest.raises(ValueError, match="finite values"):
        explain_priority_results(priority_results)


def test_missing_required_column_is_rejected():
    data = pd.DataFrame({
        "location_group_id": ["LOC-000005"],
        "size_component": [0.5],
    })

    with pytest.raises(ValueError, match="Missing required columns"):
        explain_priority_results(data)


def test_empty_input_is_rejected():
    with pytest.raises(ValueError, match="no records"):
        explain_priority_results(pd.DataFrame())


def test_non_dataframe_input_is_rejected():
    with pytest.raises(TypeError, match="pandas DataFrame"):
        explain_priority_results([])


"""Tests for USFD inspection data preprocessing."""

import pandas as pd
import pytest

from engine.preprocessing.cleaner import preprocess_inspection_data


@pytest.fixture
def inspection_data():
    return pd.DataFrame({
        "inspection_id": [" INS-001 ", "INS-002"],
        "inspection_date": ["2025-01-15", "2025-04-15"],
        "section_id": [" SEC-001 ", "SEC-001"],
        "track_id": ["UP", "UP"],
        "chainage_m": ["1250.5", "1250.5"],
        "rail_id": ["RAIL-001", "RAIL-001"],
        "defect_id": ["DEF-001", "DEF-001"],
        "defect_type": ["transverse_fissure", "transverse_fissure"],
        "size_mm": ["2.1", "2.4"],
        "signal_amplitude": ["32.5", "35.2"],
        "inspection_run": ["1", "2"],
        "weld_id": ["WELD-001", "WELD-001"],
    })


def test_preprocessing_standardises_data(inspection_data):
    result = preprocess_inspection_data(inspection_data)

    assert result["inspection_id"].iloc[0] == "INS-001"
    assert result["section_id"].iloc[0] == "SEC-001"
    assert result["chainage_m"].iloc[0] == 1250.5
    assert result["size_mm"].iloc[0] == 2.1
    assert result["inspection_run"].iloc[0] == 1


def test_preprocessing_converts_inspection_dates(inspection_data):
    result = preprocess_inspection_data(inspection_data)

    assert pd.api.types.is_datetime64_any_dtype(
        result["inspection_date"]
    )


def test_preprocessing_preserves_missing_optional_values(
    inspection_data,
):
    inspection_data["size_mm"] = ["2.1", None]

    result = preprocess_inspection_data(inspection_data)

    assert pd.isna(result["size_mm"].iloc[1])


def test_preprocessing_does_not_modify_original_data(
    inspection_data,
):
    original = inspection_data.copy(deep=True)

    preprocess_inspection_data(inspection_data)

    pd.testing.assert_frame_equal(inspection_data, original)


def test_missing_required_column_is_rejected(inspection_data):
    inspection_data = inspection_data.drop(columns=["rail_id"])

    with pytest.raises(ValueError, match="Missing required columns"):
        preprocess_inspection_data(inspection_data)


def test_missing_required_value_is_rejected(inspection_data):
    inspection_data.loc[0, "defect_id"] = None

    with pytest.raises(ValueError, match="missing values"):
        preprocess_inspection_data(inspection_data)


def test_invalid_inspection_date_is_rejected(inspection_data):
    inspection_data.loc[0, "inspection_date"] = "not-a-date"

    with pytest.raises(ValueError, match="invalid inspection dates"):
        preprocess_inspection_data(inspection_data)


def test_invalid_numeric_value_is_rejected(inspection_data):
    inspection_data.loc[0, "size_mm"] = "unknown"

    with pytest.raises(ValueError, match="invalid numeric values"):
        preprocess_inspection_data(inspection_data)


def test_negative_defect_size_is_rejected(inspection_data):
    inspection_data.loc[0, "size_mm"] = "-2.5"

    with pytest.raises(ValueError, match="cannot contain negative"):
        preprocess_inspection_data(inspection_data)


def test_invalid_inspection_run_is_rejected(inspection_data):
    inspection_data.loc[0, "inspection_run"] = "0"

    with pytest.raises(ValueError, match="positive integers"):
        preprocess_inspection_data(inspection_data)


def test_empty_dataframe_is_rejected():
    with pytest.raises(ValueError, match="no records"):
        preprocess_inspection_data(pd.DataFrame())


def test_non_dataframe_input_is_rejected():
    with pytest.raises(TypeError, match="pandas DataFrame"):
        preprocess_inspection_data([])

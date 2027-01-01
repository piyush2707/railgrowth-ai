
"""Tests for the USFD inspection data loader."""

import pandas as pd
import pytest

from engine.ingestion.loader import load_inspection_data


def test_load_inspection_data_successfully(tmp_path):
    file_path = tmp_path / "inspections.csv"

    expected = pd.DataFrame({
        "rail_id": ["R001", "R002"],
        "defect_size": [2.5, 3.1],
    })
    expected.to_csv(file_path, index=False)

    result = load_inspection_data(file_path)

    pd.testing.assert_frame_equal(result, expected)


def test_load_inspection_data_with_required_columns(tmp_path):
    file_path = tmp_path / "inspections.csv"

    pd.DataFrame({
        "rail_id": ["R001"],
        "defect_size": [2.5],
    }).to_csv(file_path, index=False)

    result = load_inspection_data(
        file_path,
        required_columns=["rail_id", "defect_size"],
    )

    assert len(result) == 1


def test_missing_file_raises_error(tmp_path):
    file_path = tmp_path / "missing.csv"

    with pytest.raises(FileNotFoundError):
        load_inspection_data(file_path)


def test_invalid_file_extension_raises_error(tmp_path):
    file_path = tmp_path / "inspections.txt"
    file_path.write_text("rail_id,defect_size\nR001,2.5")

    with pytest.raises(ValueError, match="CSV"):
        load_inspection_data(file_path)


def test_empty_file_raises_error(tmp_path):
    file_path = tmp_path / "empty.csv"
    file_path.write_text("")

    with pytest.raises(ValueError, match="empty"):
        load_inspection_data(file_path)


def test_missing_required_columns_raises_error(tmp_path):
    file_path = tmp_path / "inspections.csv"

    pd.DataFrame({
        "rail_id": ["R001"],
    }).to_csv(file_path, index=False)

    with pytest.raises(ValueError, match="Missing required columns"):
        load_inspection_data(
            file_path,
            required_columns=["rail_id", "defect_size"],
        )

"""Input-validation tests for traffic-normalized growth analysis."""

import numpy as np
import pandas as pd
import pytest

from engine.growth.traffic_normalized_growth import (
    analyse_traffic_normalized_growth,
)


def valid_history():
    """Return valid inspection history for validation tests."""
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


def test_rejects_missing_location_group_id():
    data = valid_history()
    data.loc[0, "location_group_id"] = None

    with pytest.raises(
        ValueError,
        match="Location group IDs cannot be missing",
    ):
        analyse_traffic_normalized_growth(data)


def test_rejects_invalid_inspection_dates():
    data = valid_history()
    data["inspection_date"] = (
        data["inspection_date"].astype(object)
    )
    data.loc[0, "inspection_date"] = "not-a-date"

    with pytest.raises(
        ValueError,
        match="Inspection dates contain invalid values",
    ):
        analyse_traffic_normalized_growth(data)


def test_rejects_non_finite_traffic_values():
    data = valid_history()
    data.loc[1, "cumulative_gross_tonnage"] = np.inf

    with pytest.raises(
        ValueError,
        match="must contain finite values",
    ):
        analyse_traffic_normalized_growth(data)


@pytest.mark.parametrize(
    "invalid_value",
    [-1.0, -100.0],
)
def test_rejects_negative_traffic_values(invalid_value):
    data = valid_history()
    data.loc[1, "cumulative_gross_tonnage"] = invalid_value

    with pytest.raises(
        ValueError,
        match="cannot be negative",
    ):
        analyse_traffic_normalized_growth(data)


def test_rejects_missing_required_traffic_column():
    data = valid_history().drop(
        columns=["cumulative_gross_tonnage"]
    )

    with pytest.raises(
        ValueError,
        match="Missing required columns",
    ):
        analyse_traffic_normalized_growth(data)


def test_rejects_non_finite_defect_size():
    data = valid_history()
    data.loc[1, "size_mm"] = np.inf

    with pytest.raises(
        ValueError,
        match="Defect sizes must contain finite values",
    ):
        analyse_traffic_normalized_growth(data)


def test_rejects_negative_defect_size():
    data = valid_history()
    data.loc[1, "size_mm"] = -0.5

    with pytest.raises(
        ValueError,
        match="Defect sizes cannot be negative",
    ):
        analyse_traffic_normalized_growth(data)

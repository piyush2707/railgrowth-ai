
"""Tests for repeated USFD inspection location matching."""

import pandas as pd
import pytest

from engine.matching.location_matcher import assign_location_groups


@pytest.fixture
def inspection_data():
    return pd.DataFrame({
        "inspection_id": ["INS-001", "INS-002", "INS-003", "INS-004"],
        "inspection_date": [
            "2025-01-15",
            "2025-04-15",
            "2025-07-15",
            "2025-01-15",
        ],
        "section_id": ["SEC-001"] * 4,
        "track_id": ["UP"] * 4,
        "rail_id": ["RAIL-001"] * 4,
        "rail_side": ["left"] * 4,
        "weld_id": ["WELD-001"] * 4,
        "defect_type": ["transverse_fissure"] * 4,
        "chainage_m": [1250.0, 1250.4, 1250.2, 1600.0],
        "defect_id": ["DEF-001", "DEF-001", "DEF-001", "DEF-002"],
    })


def test_repeated_inspections_are_grouped(inspection_data):
    result = assign_location_groups(inspection_data)

    ids = result.loc[
        result["inspection_id"].isin(
            ["INS-001", "INS-002", "INS-003"]
        ),
        "location_group_id",
    ]

    assert ids.nunique() == 1


def test_distant_locations_are_separated(inspection_data):
    result = assign_location_groups(inspection_data)

    first = result.loc[
        result["inspection_id"] == "INS-001",
        "location_group_id",
    ].iloc[0]

    distant = result.loc[
        result["inspection_id"] == "INS-004",
        "location_group_id",
    ].iloc[0]

    assert first != distant


def test_same_date_records_are_not_grouped(inspection_data):
    result = assign_location_groups(inspection_data)

    ids = result.loc[
        result["inspection_date"].astype(str) == "2025-01-15",
        "location_group_id",
    ]

    assert ids.nunique() == 2


def test_chainage_tolerance_is_respected(inspection_data):
    result = assign_location_groups(
        inspection_data,
        chainage_tolerance_m=0.1,
    )

    first = result.loc[
        result["inspection_id"] == "INS-001",
        "location_group_id",
    ].iloc[0]

    second = result.loc[
        result["inspection_id"] == "INS-002",
        "location_group_id",
    ].iloc[0]

    assert first != second


def test_different_rail_ids_are_separated(inspection_data):
    inspection_data.loc[3, "rail_id"] = "RAIL-OTHER"
    inspection_data.loc[3, "chainage_m"] = 1250.1
    inspection_data.loc[3, "inspection_date"] = "2025-10-15"

    result = assign_location_groups(inspection_data)

    first = result.loc[
        result["inspection_id"] == "INS-001",
        "location_group_id",
    ].iloc[0]

    other = result.loc[
        result["inspection_id"] == "INS-004",
        "location_group_id",
    ].iloc[0]

    assert first != other


def test_original_data_is_not_modified(inspection_data):
    original = inspection_data.copy(deep=True)

    assign_location_groups(inspection_data)

    pd.testing.assert_frame_equal(inspection_data, original)


def test_missing_chainage_is_rejected(inspection_data):
    inspection_data.loc[0, "chainage_m"] = None

    with pytest.raises(ValueError, match="Chainage cannot be missing"):
        assign_location_groups(inspection_data)


@pytest.mark.parametrize(
    "invalid_chainage",
    [
        "not-a-number",
        float("inf"),
        float("-inf"),
        True,
        -1.0,
    ],
)
def test_invalid_chainage_values_are_rejected(
    inspection_data,
    invalid_chainage,
):
    inspection_data["chainage_m"] = (
        inspection_data["chainage_m"].astype(object)
    )
    inspection_data.loc[0, "chainage_m"] = invalid_chainage

    with pytest.raises(ValueError, match="Chainage"):
        assign_location_groups(inspection_data)


def test_duplicate_inspection_ids_are_rejected(inspection_data):
    inspection_data.loc[1, "inspection_id"] = "INS-001"

    with pytest.raises(ValueError, match="must be unique"):
        assign_location_groups(inspection_data)


def test_invalid_tolerance_is_rejected(inspection_data):
    with pytest.raises(ValueError, match="positive number"):
        assign_location_groups(
            inspection_data,
            chainage_tolerance_m=0,
        )


@pytest.mark.parametrize(
    "tolerance",
    [
        float("nan"),
        float("inf"),
        float("-inf"),
    ],
)
def test_non_finite_tolerance_is_rejected(
    inspection_data,
    tolerance,
):
    with pytest.raises(ValueError, match="positive number"):
        assign_location_groups(
            inspection_data,
            chainage_tolerance_m=tolerance,
        )


def test_empty_input_is_rejected():
    with pytest.raises(ValueError, match="no records"):
        assign_location_groups(pd.DataFrame())


def test_missing_required_column_is_rejected(inspection_data):
    inspection_data = inspection_data.drop(columns=["rail_id"])

    with pytest.raises(ValueError, match="Missing required columns"):
        assign_location_groups(inspection_data)


def test_missing_inspection_date_is_rejected(inspection_data):
    inspection_data.loc[0, "inspection_date"] = None

    with pytest.raises(
        ValueError,
        match="Inspection dates cannot be missing",
    ):
        assign_location_groups(inspection_data)

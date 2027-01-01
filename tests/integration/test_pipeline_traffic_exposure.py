
"""Integration tests for traffic analysis in the pipeline."""

from pathlib import Path

import pytest

from engine.pipeline import run_analysis


SAMPLE_FILE = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "samples"
    / "sample_inspections.csv"
)


def test_pipeline_includes_traffic_exposure_for_each_location():
    results = run_analysis(
        file_path=SAMPLE_FILE,
        size_reference_mm=10.0,
        growth_reference_mm_per_year=5.0,
    )

    inspections = results["inspections"]

    required_columns = {
        "previous_cumulative_gross_tonnage",
        "traffic_increment_gross_tonnage",
        "traffic_exposure_status",
    }

    assert required_columns.issubset(inspections.columns)

    expected_increments = {
        "DEF-001": [25.0, 27.0, 26.0],
        "DEF-002": [25.0, 27.0],
        "DEF-003": [21.0, 23.0],
    }

    assert inspections["location_group_id"].nunique() == 3

    for defect_id, expected in expected_increments.items():
        records = inspections[
            inspections["defect_id"] == defect_id
        ].sort_values("inspection_date")

        assert len(records) == len(expected) + 1

        assert records.iloc[0]["traffic_exposure_status"] == (
            "baseline"
        )

        subsequent = records.iloc[1:]

        assert subsequent["traffic_exposure_status"].eq(
            "positive_increment"
        ).all()

        assert (
            subsequent["traffic_increment_gross_tonnage"].tolist()
            == expected
        )


def test_pipeline_includes_traffic_normalized_growth():
    results = run_analysis(
        file_path=SAMPLE_FILE,
        size_reference_mm=10.0,
        growth_reference_mm_per_year=5.0,
    )

    growth = results["growth"]

    required_columns = {
        "traffic_exposure_change",
        "growth_per_traffic_unit",
        "traffic_growth_status",
    }

    assert required_columns.issubset(growth.columns)
    assert len(growth) == 3

    assert growth["traffic_growth_status"].eq(
        "descriptive_ratio"
    ).all()


def test_pipeline_traffic_normalized_values_match_sample_data():
    results = run_analysis(
        file_path=SAMPLE_FILE,
        size_reference_mm=10.0,
        growth_reference_mm_per_year=5.0,
    )

    inspections = results["inspections"]
    growth = results["growth"].set_index("location_group_id")

    expected = {
        "DEF-001": (78.0, 1.2 / 78.0),
        "DEF-002": (52.0, 0.6 / 52.0),
        "DEF-003": (44.0, 0.1 / 44.0),
    }

    for defect_id, (exposure, ratio) in expected.items():
        location_id = inspections.loc[
            inspections["defect_id"] == defect_id,
            "location_group_id",
        ].iloc[0]

        result = growth.loc[location_id]

        assert result["traffic_exposure_change"] == pytest.approx(
            exposure
        )

        assert result["growth_per_traffic_unit"] == pytest.approx(
            ratio
        )

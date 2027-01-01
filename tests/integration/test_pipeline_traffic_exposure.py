
"""Integration tests for traffic exposure in the analysis pipeline."""

from pathlib import Path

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

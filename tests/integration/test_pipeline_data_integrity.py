
from pathlib import Path

from engine.pipeline import run_analysis


SAMPLE_FILE = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "samples"
    / "sample_inspections.csv"
)


def test_pipeline_preserves_all_valid_inspection_records():
    results = run_analysis(
        file_path=SAMPLE_FILE,
        size_reference_mm=10.0,
        growth_reference_mm_per_year=5.0,
    )

    inspections = results["inspections"]

    assert len(inspections) == 10
    assert inspections["inspection_id"].is_unique
    assert inspections["inspection_id"].notna().all()


def test_pipeline_assigns_location_groups_to_all_inspections():
    results = run_analysis(
        file_path=SAMPLE_FILE,
        size_reference_mm=10.0,
        growth_reference_mm_per_year=5.0,
    )

    inspections = results["inspections"]

    assert "location_group_id" in inspections.columns
    assert inspections["location_group_id"].notna().all()
    assert inspections["location_group_id"].nunique() == 3


def test_pipeline_keeps_inspection_dates_valid():
    results = run_analysis(
        file_path=SAMPLE_FILE,
        size_reference_mm=10.0,
        growth_reference_mm_per_year=5.0,
    )

    inspections = results["inspections"]

    assert inspections["inspection_date"].notna().all()

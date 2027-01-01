
"""Validation tests for the synthetic USFD demonstration dataset."""

from pathlib import Path

import pandas as pd
import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[2]
SAMPLE_FILE = (
    PROJECT_ROOT
    / "data"
    / "samples"
    / "sample_inspections.csv"
)


@pytest.fixture
def sample_data():
    return pd.read_csv(SAMPLE_FILE)


def test_sample_dataset_exists():
    assert SAMPLE_FILE.is_file()


def test_sample_dataset_is_not_empty(sample_data):
    assert not sample_data.empty


def test_sample_dataset_has_required_columns(sample_data):
    required = {
        "inspection_id",
        "inspection_date",
        "section_id",
        "track_id",
        "chainage_m",
        "rail_id",
        "defect_id",
        "defect_type",
        "size_mm",
        "source_reference",
    }

    assert required.issubset(sample_data.columns)


def test_inspection_identifiers_are_unique(sample_data):
    assert sample_data["inspection_id"].is_unique


def test_inspection_dates_are_valid(sample_data):
    dates = pd.to_datetime(
        sample_data["inspection_date"],
        errors="coerce",
    )

    assert dates.notna().all()


def test_chainage_values_are_non_negative(sample_data):
    chainage = pd.to_numeric(
        sample_data["chainage_m"],
        errors="coerce",
    )

    assert chainage.notna().all()
    assert (chainage >= 0).all()


def test_defect_sizes_are_non_negative(sample_data):
    sizes = pd.to_numeric(
        sample_data["size_mm"],
        errors="coerce",
    )

    assert sizes.notna().all()
    assert (sizes >= 0).all()


def test_sample_records_are_marked_synthetic(sample_data):
    assert sample_data["source_reference"].eq(
        "SYNTHETIC-DEMO"
    ).all()


def test_sample_contains_repeated_inspection_histories(sample_data):
    history_counts = sample_data.groupby(
        ["section_id", "track_id", "rail_id", "defect_id"]
    )["inspection_id"].count()

    assert (history_counts >= 2).all()


def test_sample_contains_multiple_defect_categories(sample_data):
    assert sample_data["defect_type"].nunique() >= 2


def test_inspection_run_numbers_are_positive_integers(sample_data):
    runs = pd.to_numeric(
        sample_data["inspection_run"],
        errors="coerce",
    )

    assert runs.notna().all()
    assert (runs >= 1).all()
    assert (runs % 1 == 0).all()

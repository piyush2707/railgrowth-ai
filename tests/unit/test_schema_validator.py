
"""Tests for USFD inspection record schema validation."""

import json

import pytest

from engine.ingestion.schema_validator import (
    load_schema,
    validate_inspection_record,
)


@pytest.fixture
def valid_record():
    return {
        "inspection_id": "INS-001",
        "inspection_date": "2026-12-15",
        "location": {
            "section_id": "SEC-01",
            "track_id": "UP",
            "chainage_m": 1250.5,
        },
        "rail": {
            "rail_id": "RAIL-001",
            "rail_type": "60kg",
            "rail_side": "left",
            "weld_id": None,
        },
        "defect": {
            "defect_id": "DEF-001",
            "defect_type": "transverse_fissure",
            "size_mm": 3.2,
            "signal_amplitude": 42.5,
            "amplitude_unit": "dB",
            "diagnostic_parameters": {
                "confidence": 0.91,
            },
        },
    }


def test_valid_record_passes_validation(valid_record):
    errors = validate_inspection_record(valid_record)

    assert errors == []


def test_missing_required_field_is_reported(valid_record):
    del valid_record["inspection_id"]

    errors = validate_inspection_record(valid_record)

    assert any("inspection_id" in error for error in errors)


def test_invalid_inspection_date_is_reported(valid_record):
    valid_record["inspection_date"] = "15-12-2026"

    errors = validate_inspection_record(valid_record)

    assert any("inspection_date" in error for error in errors)


def test_negative_chainage_is_rejected(valid_record):
    valid_record["location"]["chainage_m"] = -10

    errors = validate_inspection_record(valid_record)

    assert any("chainage_m" in error for error in errors)


def test_negative_defect_size_is_rejected(valid_record):
    valid_record["defect"]["size_mm"] = -1

    errors = validate_inspection_record(valid_record)

    assert any("size_mm" in error for error in errors)


def test_non_object_record_is_rejected():
    errors = validate_inspection_record(["invalid"])

    assert errors == ["Inspection record must be a JSON object."]


def test_additional_top_level_field_is_rejected(valid_record):
    valid_record["unexpected_field"] = "not allowed"

    errors = validate_inspection_record(valid_record)

    assert any("unexpected_field" in error for error in errors)


def test_load_schema_rejects_invalid_json(tmp_path):
    schema_file = tmp_path / "invalid.json"
    schema_file.write_text("{invalid json", encoding="utf-8")

    with pytest.raises(ValueError, match="invalid JSON"):
        load_schema(schema_file)


def test_load_schema_rejects_invalid_schema(tmp_path):
    schema_file = tmp_path / "invalid_schema.json"
    schema_file.write_text(
        json.dumps({"type": "not-a-valid-json-type"}),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Draft 2020-12"):
        load_schema(schema_file)


def test_missing_schema_file_raises_error(tmp_path):
    schema_file = tmp_path / "missing.json"

    with pytest.raises(FileNotFoundError):
        load_schema(schema_file)

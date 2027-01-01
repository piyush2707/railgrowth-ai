
"""Validate USFD inspection records against the project schema."""

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker
from jsonschema.exceptions import SchemaError


DEFAULT_SCHEMA_PATH = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "schemas"
    / "usfd_schema.json"
)


def load_schema(schema_path: str | Path = DEFAULT_SCHEMA_PATH) -> dict:
    """Load and verify the USFD JSON Schema."""
    path = Path(schema_path)

    if not path.is_file():
        raise FileNotFoundError(f"USFD schema not found: {path}")

    try:
        with path.open("r", encoding="utf-8") as schema_file:
            schema = json.load(schema_file)
    except json.JSONDecodeError as exc:
        raise ValueError("The USFD schema contains invalid JSON.") from exc

    try:
        Draft202012Validator.check_schema(schema)
    except SchemaError as exc:
        raise ValueError("The USFD schema is not valid Draft 2020-12.") from exc

    return schema


def validate_inspection_record(
    record: dict[str, Any],
    schema_path: str | Path = DEFAULT_SCHEMA_PATH,
) -> list[str]:
    """Return validation errors for one USFD inspection record.

    An empty list means the record passed schema validation.
    """
    if not isinstance(record, dict):
        return ["Inspection record must be a JSON object."]

    schema = load_schema(schema_path)
    validator = Draft202012Validator(
        schema,
        format_checker=FormatChecker(),
    )

    errors = []

    for error in validator.iter_errors(record):
        field_path = ".".join(str(part) for part in error.absolute_path)
        location = field_path or "<root>"
        errors.append(f"{location}: {error.message}")

    return sorted(errors)

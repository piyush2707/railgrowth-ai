
"""
USFD data ingestion and validation module.

Provides tools for loading inspection records and
validating them against the project's data schema.
"""

from engine.ingestion.loader import load_inspection_data
from engine.ingestion.schema_validator import (
    load_schema,
    validate_inspection_record,
)

__all__ = [
    "load_inspection_data",
    "load_schema",
    "validate_inspection_record",
]

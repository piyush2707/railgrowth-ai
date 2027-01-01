
"""Load and validate USFD inspection data."""

from pathlib import Path
from collections.abc import Sequence

import pandas as pd


def load_inspection_data(
    file_path: str | Path,
    required_columns: Sequence[str] | None = None,
) -> pd.DataFrame:
    """Load inspection records from a CSV file.

    Args:
        file_path: Location of the CSV file.
        required_columns: Optional columns that must be present.

    Returns:
        A DataFrame containing the inspection records.

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the file is invalid or required columns are missing.
    """
    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(f"Inspection file not found: {path}")

    if path.suffix.lower() != ".csv":
        raise ValueError("Inspection data must be provided as a CSV file.")

    try:
        data = pd.read_csv(path)
    except pd.errors.EmptyDataError as exc:
        raise ValueError("The inspection file is empty.") from exc
    except pd.errors.ParserError as exc:
        raise ValueError("The inspection CSV could not be parsed.") from exc

    if data.empty:
        raise ValueError("The inspection file contains no records.")

    if data.columns.duplicated().any():
        raise ValueError("The inspection file contains duplicate column names.")

    if required_columns is not None:
        missing = set(required_columns) - set(data.columns)

        if missing:
            names = ", ".join(sorted(missing))
            raise ValueError(f"Missing required columns: {names}")

    return data


"""Clean and standardise USFD inspection records."""

import pandas as pd


REQUIRED_COLUMNS = {
    "inspection_id",
    "inspection_date",
    "section_id",
    "track_id",
    "chainage_m",
    "rail_id",
    "defect_id",
    "defect_type",
}

NUMERIC_COLUMNS = [
    "chainage_m",
    "size_mm",
    "signal_amplitude",
    "axle_load_tonnes",
    "cumulative_gross_tonnage",
    "inspection_run",
]

TEXT_COLUMNS = [
    "inspection_id",
    "section_id",
    "track_id",
    "rail_id",
    "rail_type",
    "rail_side",
    "weld_id",
    "defect_id",
    "defect_type",
    "amplitude_unit",
    "source_reference",
]


def preprocess_inspection_data(data: pd.DataFrame) -> pd.DataFrame:
    """Return a cleaned copy of USFD inspection records.

    Missing optional measurements are preserved as missing values.
    Invalid dates and numeric values raise descriptive errors.
    """
    if not isinstance(data, pd.DataFrame):
        raise TypeError("Inspection data must be a pandas DataFrame.")

    if data.empty:
        raise ValueError("Inspection data contains no records.")

    if data.columns.duplicated().any():
        raise ValueError("Inspection data contains duplicate column names.")

    missing_columns = REQUIRED_COLUMNS - set(data.columns)

    if missing_columns:
        names = ", ".join(sorted(missing_columns))
        raise ValueError(f"Missing required columns: {names}")

    cleaned = data.copy()

    for column in TEXT_COLUMNS:
        if column in cleaned.columns:
            cleaned[column] = cleaned[column].map(
                lambda value: (
                    value.strip()
                    if isinstance(value, str)
                    else value
                )
            )
            cleaned[column] = cleaned[column].replace("", pd.NA)

    for column in REQUIRED_COLUMNS:
        if cleaned[column].isna().any():
            raise ValueError(
                f"Required field '{column}' contains missing values."
            )

    dates = pd.to_datetime(
        cleaned["inspection_date"],
        format="mixed",
        errors="coerce",
    )

    if dates.isna().any():
        raise ValueError(
            "Inspection data contains invalid inspection dates."
        )

    cleaned["inspection_date"] = dates

    for column in NUMERIC_COLUMNS:
        if column not in cleaned.columns:
            continue

        converted = pd.to_numeric(
            cleaned[column],
            errors="coerce",
        )

        invalid = cleaned[column].notna() & converted.isna()

        if invalid.any():
            raise ValueError(
                f"Column '{column}' contains invalid numeric values."
            )

        cleaned[column] = converted

    non_negative_columns = [
        "chainage_m",
        "size_mm",
        "axle_load_tonnes",
        "cumulative_gross_tonnage",
    ]

    for column in non_negative_columns:
        if column in cleaned.columns:
            invalid = cleaned[column].dropna() < 0

            if invalid.any():
                raise ValueError(
                    f"Column '{column}' cannot contain negative values."
                )

    if "inspection_run" in cleaned.columns:
        runs = cleaned["inspection_run"].dropna()

        if ((runs < 1) | (runs % 1 != 0)).any():
            raise ValueError(
                "Inspection run numbers must be positive integers."
            )

        cleaned["inspection_run"] = cleaned[
            "inspection_run"
        ].astype("Int64")

    return cleaned

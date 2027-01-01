
"""Calculate transparent screening indices for maintenance prioritisation."""

import numpy as np
import pandas as pd


REQUIRED_COLUMNS = {
    "location_group_id",
    "latest_size_mm",
    "growth_rate_mm_per_year",
}


def calculate_priority_index(
    data: pd.DataFrame,
    size_reference_mm: float,
    growth_reference_mm_per_year: float,
) -> pd.DataFrame:
    """Calculate a screening index using size and observed growth.

    Each input is normalised against an explicitly supplied
    engineering reference value and capped at 1.

    The resulting index ranges from 0 to 100. It is a transparent
    ranking aid, not a calibrated failure probability or safety limit.
    """
    if not isinstance(data, pd.DataFrame):
        raise TypeError("Input data must be a pandas DataFrame.")

    if data.empty:
        raise ValueError("Input data contains no records.")

    for name, value in (
        ("size_reference_mm", size_reference_mm),
        ("growth_reference_mm_per_year", growth_reference_mm_per_year),
    ):
        if (
            not isinstance(value, (int, float))
            or isinstance(value, bool)
            or not np.isfinite(value)
            or value <= 0
        ):
            raise ValueError(f"{name} must be a finite positive number.")

    missing = REQUIRED_COLUMNS - set(data.columns)

    if missing:
        names = ", ".join(sorted(missing))
        raise ValueError(f"Missing required columns: {names}")

    result = data.copy()

    if result["location_group_id"].isna().any():
        raise ValueError("Location group IDs cannot be missing.")

    if result["location_group_id"].duplicated().any():
        raise ValueError("Location group IDs must be unique.")

    for column in (
        "latest_size_mm",
        "growth_rate_mm_per_year",
    ):
        converted = pd.to_numeric(result[column], errors="coerce")

        invalid = result[column].notna() & converted.isna()

        if invalid.any():
            raise ValueError(
                f"Column '{column}' contains invalid numeric values."
            )

        if not np.isfinite(converted.dropna().to_numpy(dtype=float)).all():
            raise ValueError(
                f"Column '{column}' must contain finite values."
            )

        result[column] = converted

    if (result["latest_size_mm"].dropna() < 0).any():
        raise ValueError("Defect sizes cannot be negative.")

    size_component = (
        result["latest_size_mm"] / size_reference_mm
    ).clip(lower=0, upper=1)

    growth_component = (
        result["growth_rate_mm_per_year"].clip(lower=0)
        / growth_reference_mm_per_year
    ).clip(lower=0, upper=1)

    complete = (
        result["latest_size_mm"].notna()
        & result["growth_rate_mm_per_year"].notna()
    )

    result["size_component"] = size_component
    result["growth_component"] = growth_component

    result["priority_index"] = (
        100 * (0.5 * size_component + 0.5 * growth_component)
    ).where(complete)

    result["priority_status"] = np.where(
        complete,
        "screening_index_available",
        "insufficient_data",
    )

    return result

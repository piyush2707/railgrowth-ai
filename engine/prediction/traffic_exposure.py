
"""Derive traffic exposure between inspections for matched locations."""

import numpy as np
import pandas as pd


REQUIRED_COLUMNS = {
    "location_group_id",
    "inspection_date",
    "cumulative_gross_tonnage",
}


def calculate_traffic_exposure(data: pd.DataFrame) -> pd.DataFrame:
    """Calculate cumulative gross-tonnage increments per location.

    The source-defined tonnage unit is preserved. Values are not
    converted because source datasets may use different conventions.

    Duplicate inspection dates are flagged rather than treated as
    separate traffic intervals. Missing cumulative values remain
    missing and do not become zero.
    """
    if not isinstance(data, pd.DataFrame):
        raise TypeError("Inspection data must be a pandas DataFrame.")

    if data.empty:
        raise ValueError("Inspection data contains no records.")

    missing = REQUIRED_COLUMNS - set(data.columns)

    if missing:
        names = ", ".join(sorted(missing))
        raise ValueError(f"Missing required columns: {names}")

    records = data.copy().reset_index(drop=True)

    if records["location_group_id"].isna().any():
        raise ValueError("Location group IDs cannot be missing.")

    dates = pd.to_datetime(
        records["inspection_date"],
        errors="coerce",
    )

    if dates.isna().any():
        raise ValueError("Inspection dates contain invalid values.")

    tonnage = pd.to_numeric(
        records["cumulative_gross_tonnage"],
        errors="coerce",
    )

    invalid_tonnage = (
        records["cumulative_gross_tonnage"].notna()
        & tonnage.isna()
    )

    if invalid_tonnage.any():
        raise ValueError(
            "Cumulative gross tonnage contains invalid numeric values."
        )

    valid_tonnage = tonnage.dropna().to_numpy(dtype=float)

    if not np.isfinite(valid_tonnage).all():
        raise ValueError(
            "Cumulative gross tonnage must contain finite values."
        )

    if (valid_tonnage < 0).any():
        raise ValueError(
            "Cumulative gross tonnage cannot be negative."
        )

    records["inspection_date"] = dates
    records["cumulative_gross_tonnage"] = tonnage

    previous_values = [np.nan] * len(records)
    increments = [np.nan] * len(records)
    statuses = [""] * len(records)

    for _, group in records.groupby(
        "location_group_id",
        sort=True,
    ):
        ordered = group.sort_values(
            "inspection_date",
            kind="stable",
        )

        duplicate_dates = ordered["inspection_date"].duplicated(
            keep=False
        )

        previous_tonnage = None

        for position, row in ordered.iterrows():
            current_tonnage = row["cumulative_gross_tonnage"]

            if duplicate_dates.loc[position]:
                statuses[position] = "duplicate_inspection_date"
                continue

            if pd.isna(current_tonnage):
                statuses[position] = "missing_cumulative_tonnage"
                continue

            current_tonnage = float(current_tonnage)

            if previous_tonnage is None:
                statuses[position] = "baseline"
            else:
                previous_values[position] = previous_tonnage
                difference = current_tonnage - previous_tonnage

                if difference > 0:
                    increments[position] = difference
                    statuses[position] = "positive_increment"
                elif difference == 0:
                    increments[position] = 0.0
                    statuses[position] = "no_increment"
                else:
                    statuses[position] = "cumulative_decrease"

            previous_tonnage = current_tonnage

    records["previous_cumulative_gross_tonnage"] = previous_values
    records["traffic_increment_gross_tonnage"] = increments
    records["traffic_exposure_status"] = statuses

    return records

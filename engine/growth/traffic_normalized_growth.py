
"""Calculate observed defect-size change relative to traffic exposure."""

import numpy as np
import pandas as pd


REQUIRED_COLUMNS = {
    "location_group_id",
    "inspection_date",
    "size_mm",
    "cumulative_gross_tonnage",
}


def analyse_traffic_normalized_growth(
    data: pd.DataFrame,
) -> pd.DataFrame:
    """Calculate size change per unit of reported traffic exposure.

    The source-defined cumulative gross-tonnage unit is preserved.
    Results are descriptive ratios, not causal or validated
    engineering growth models.
    """
    if not isinstance(data, pd.DataFrame):
        raise TypeError("Inspection data must be a pandas DataFrame.")

    if data.empty:
        raise ValueError("Inspection data contains no records.")

    missing = REQUIRED_COLUMNS - set(data.columns)

    if missing:
        names = ", ".join(sorted(missing))
        raise ValueError(f"Missing required columns: {names}")

    records = data.copy()

    if records["location_group_id"].isna().any():
        raise ValueError("Location group IDs cannot be missing.")

    records["inspection_date"] = pd.to_datetime(
        records["inspection_date"],
        errors="coerce",
    )

    if records["inspection_date"].isna().any():
        raise ValueError("Inspection dates contain invalid values.")

    records["size_mm"] = pd.to_numeric(
        records["size_mm"],
        errors="coerce",
    )

    if (
        records["size_mm"].isna()
        & data["size_mm"].notna()
    ).any():
        raise ValueError("Defect sizes contain invalid numeric values.")

    valid_sizes = records["size_mm"].dropna().to_numpy(dtype=float)

    if not np.isfinite(valid_sizes).all():
        raise ValueError("Defect sizes must contain finite values.")

    if (valid_sizes < 0).any():
        raise ValueError("Defect sizes cannot be negative.")

    records["cumulative_gross_tonnage"] = pd.to_numeric(
        records["cumulative_gross_tonnage"],
        errors="coerce",
    )

    invalid_tonnage = (
        data["cumulative_gross_tonnage"].notna()
        & records["cumulative_gross_tonnage"].isna()
    )

    if invalid_tonnage.any():
        raise ValueError(
            "Cumulative gross tonnage contains invalid numeric values."
        )

    valid_tonnage = (
        records["cumulative_gross_tonnage"]
        .dropna()
        .to_numpy(dtype=float)
    )

    if not np.isfinite(valid_tonnage).all():
        raise ValueError(
            "Cumulative gross tonnage must contain finite values."
        )

    if (valid_tonnage < 0).any():
        raise ValueError(
            "Cumulative gross tonnage cannot be negative."
        )

    results = []

    for group_id, group in records.groupby(
        "location_group_id",
        sort=True,
    ):
        group = group.sort_values(
            "inspection_date",
            kind="stable",
        )

        result = {
            "location_group_id": group_id,
            "initial_size_mm": np.nan,
            "latest_size_mm": np.nan,
            "observed_change_mm": np.nan,
            "traffic_exposure_change": np.nan,
            "growth_per_traffic_unit": np.nan,
            "traffic_growth_status": "insufficient_measurements",
        }

        if group["inspection_date"].duplicated().any():
            result["traffic_growth_status"] = (
                "duplicate_inspection_date"
            )
            results.append(result)
            continue

        measured = group.dropna(
            subset=["size_mm", "cumulative_gross_tonnage"]
        )

        if len(measured) < 2:
            result["traffic_growth_status"] = (
                "insufficient_measurements"
            )
            results.append(result)
            continue

        first = measured.iloc[0]
        last = measured.iloc[-1]

        tonnage_values = measured[
            "cumulative_gross_tonnage"
        ].to_numpy(dtype=float)

        has_intermediate_decrease = bool(
            (np.diff(tonnage_values) < 0).any()
        )

        exposure = (
            float(last["cumulative_gross_tonnage"])
            - float(first["cumulative_gross_tonnage"])
        )

        change = float(last["size_mm"] - first["size_mm"])

        result["initial_size_mm"] = float(first["size_mm"])
        result["latest_size_mm"] = float(last["size_mm"])
        result["observed_change_mm"] = change
        result["traffic_exposure_change"] = exposure

        if has_intermediate_decrease or exposure < 0:
            result["traffic_growth_status"] = (
                "cumulative_decrease"
            )
        elif exposure == 0:
            result["traffic_growth_status"] = (
                "zero_traffic_exposure"
            )
        else:
            result["growth_per_traffic_unit"] = change / exposure
            result["traffic_growth_status"] = "descriptive_ratio"

        results.append(result)

    return pd.DataFrame(results)

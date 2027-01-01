
"""Analyse observed defect-size changes across inspection runs."""

import numpy as np
import pandas as pd


REQUIRED_COLUMNS = {
    "location_group_id",
    "inspection_date",
    "size_mm",
}


def analyse_defect_growth(data: pd.DataFrame) -> pd.DataFrame:
    """Calculate observed growth metrics for matched defect locations.

    Growth rates are calculated from the first and last valid
    defect-size measurements within each location group.

    Groups with fewer than two valid measurements are retained
    with unavailable growth metrics.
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

    dates = pd.to_datetime(
        records["inspection_date"],
        errors="coerce",
    )

    if dates.isna().any():
        raise ValueError("Inspection dates contain invalid values.")

    records["inspection_date"] = dates

    sizes = pd.to_numeric(
        records["size_mm"],
        errors="coerce",
    )

    invalid_sizes = records["size_mm"].notna() & sizes.isna()

    if invalid_sizes.any():
        raise ValueError("Defect sizes contain invalid numeric values.")

    if (sizes.dropna() < 0).any():
        raise ValueError("Defect sizes cannot be negative.")

    if not np.isfinite(sizes.dropna().to_numpy(dtype=float)).all():
        raise ValueError("Defect sizes must contain finite values.")

    records["size_mm"] = sizes

    results = []

    for group_id, group in records.groupby(
        "location_group_id",
        sort=True,
    ):
        group = group.sort_values(
            ["inspection_date"],
            kind="stable",
        )

        measured = group.dropna(subset=["size_mm"])

        result = {
            "location_group_id": group_id,
            "inspection_count": len(group),
            "valid_measurement_count": len(measured),
            "first_inspection_date": pd.NaT,
            "last_inspection_date": pd.NaT,
            "initial_size_mm": np.nan,
            "latest_size_mm": np.nan,
            "observed_change_mm": np.nan,
            "elapsed_days": np.nan,
            "growth_rate_mm_per_day": np.nan,
            "growth_rate_mm_per_year": np.nan,
            "growth_status": "insufficient_measurements",
        }

        if len(measured) >= 2:
            first = measured.iloc[0]
            last = measured.iloc[-1]

            elapsed_days = (
                last["inspection_date"] - first["inspection_date"]
            ).total_seconds() / 86400

            if elapsed_days <= 0:
                result["growth_status"] = "invalid_time_interval"
            else:
                change = float(last["size_mm"] - first["size_mm"])
                daily_rate = change / elapsed_days

                result.update({
                    "first_inspection_date": first["inspection_date"],
                    "last_inspection_date": last["inspection_date"],
                    "initial_size_mm": float(first["size_mm"]),
                    "latest_size_mm": float(last["size_mm"]),
                    "observed_change_mm": change,
                    "elapsed_days": elapsed_days,
                    "growth_rate_mm_per_day": daily_rate,
                    "growth_rate_mm_per_year": daily_rate * 365.25,
                    "growth_status": (
                        "growth"
                        if change > 0
                        else "decrease"
                        if change < 0
                        else "no_observed_change"
                    ),
                })

        results.append(result)

    return pd.DataFrame(results)


"""Estimate statistical uncertainty in observed defect growth rates."""

import numpy as np
import pandas as pd
from scipy.stats import linregress, t


REQUIRED_COLUMNS = {
    "location_group_id",
    "inspection_date",
    "size_mm",
}


def estimate_growth_uncertainty(
    data: pd.DataFrame,
    confidence_level: float = 0.95,
) -> pd.DataFrame:
    """Estimate linear growth-rate uncertainty for matched locations.

    At least three valid measurements on distinct inspection dates
    are required to estimate a regression confidence interval.

    Rates are expressed in millimetres per day.
    """
    if not isinstance(data, pd.DataFrame):
        raise TypeError("Inspection data must be a pandas DataFrame.")

    if data.empty:
        raise ValueError("Inspection data contains no records.")

    if (
        not isinstance(confidence_level, (int, float))
        or isinstance(confidence_level, bool)
        or not 0 < confidence_level < 1
    ):
        raise ValueError("Confidence level must be between 0 and 1.")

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

    sizes = pd.to_numeric(records["size_mm"], errors="coerce")

    invalid = records["size_mm"].notna() & sizes.isna()

    if invalid.any():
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
        measured = (
            group.dropna(subset=["size_mm"])
            .sort_values("inspection_date")
            .drop_duplicates(subset=["inspection_date"])
        )

        result = {
            "location_group_id": group_id,
            "measurement_count": len(measured),
            "confidence_level": confidence_level,
            "estimated_growth_rate_mm_per_day": np.nan,
            "standard_error_mm_per_day": np.nan,
            "confidence_interval_lower": np.nan,
            "confidence_interval_upper": np.nan,
            "uncertainty_status": "insufficient_measurements",
        }

        if len(measured) >= 3:
            elapsed_days = (
                measured["inspection_date"] - measured["inspection_date"].min()
            ).dt.total_seconds().to_numpy() / 86400

            sizes_array = measured["size_mm"].to_numpy(dtype=float)

            regression = linregress(elapsed_days, sizes_array)

            degrees_of_freedom = len(measured) - 2

            if not np.isfinite(regression.stderr):
                result["uncertainty_status"] = (
                    "uncertainty_not_estimable"
                )
            else:
                critical_value = t.ppf(
                    (1 + confidence_level) / 2,
                    degrees_of_freedom,
                )

                margin = critical_value * regression.stderr

                result.update({
                    "estimated_growth_rate_mm_per_day": regression.slope,
                    "standard_error_mm_per_day": regression.stderr,
                    "confidence_interval_lower": regression.slope - margin,
                    "confidence_interval_upper": regression.slope + margin,
                    "uncertainty_status": "estimated",
                })

        results.append(result)

    return pd.DataFrame(results)

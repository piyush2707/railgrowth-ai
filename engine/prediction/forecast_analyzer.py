
"""Forecast defect-size trends from repeated USFD measurements."""

import numpy as np
import pandas as pd
from scipy.stats import linregress, t


REQUIRED_COLUMNS = {
    "location_group_id",
    "inspection_date",
    "size_mm",
}


def forecast_defect_growth(
    data: pd.DataFrame,
    forecast_horizon_days: float = 90.0,
    confidence_level: float = 0.95,
    minimum_measurements: int = 4,
) -> pd.DataFrame:
    """Extrapolate defect-size trends for matched rail locations.

    A linear regression is fitted independently for each location.
    At least four valid measurements on distinct inspection dates
    are required to produce a forecast.

    Prediction intervals describe statistical regression uncertainty.
    They do not include all measurement, matching or operational
    uncertainties and must not be interpreted as safety limits.
    """
    if not isinstance(data, pd.DataFrame):
        raise TypeError("Inspection data must be a pandas DataFrame.")

    if data.empty:
        raise ValueError("Inspection data contains no records.")

    if (
        not isinstance(forecast_horizon_days, (int, float))
        or isinstance(forecast_horizon_days, bool)
        or not np.isfinite(forecast_horizon_days)
        or forecast_horizon_days <= 0
    ):
        raise ValueError(
            "Forecast horizon must be a finite positive number."
        )

    if (
        not isinstance(confidence_level, (int, float))
        or isinstance(confidence_level, bool)
        or not 0 < confidence_level < 1
    ):
        raise ValueError("Confidence level must be between 0 and 1.")

    if (
        not isinstance(minimum_measurements, int)
        or isinstance(minimum_measurements, bool)
        or minimum_measurements < 4
    ):
        raise ValueError(
            "Minimum measurements must be an integer of at least 4."
        )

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

    records["inspection_date"] = dates
    records["size_mm"] = sizes

    results = []

    for group_id, group in records.groupby(
        "location_group_id",
        sort=True,
    ):
        measured = (
            group.dropna(subset=["size_mm"])
            .sort_values("inspection_date", kind="stable")
            .drop_duplicates(subset=["inspection_date"])
        )

        result = {
            "location_group_id": group_id,
            "measurement_count": len(measured),
            "forecast_horizon_days": float(forecast_horizon_days),
            "confidence_level": float(confidence_level),
            "forecast_date": pd.NaT,
            "latest_size_mm": np.nan,
            "predicted_size_mm": np.nan,
            "prediction_interval_lower_mm": np.nan,
            "prediction_interval_upper_mm": np.nan,
            "growth_rate_mm_per_day": np.nan,
            "forecast_status": "insufficient_measurements",
        }

        if len(measured) < minimum_measurements:
            results.append(result)
            continue

        origin = measured["inspection_date"].min()

        elapsed_days = (
            measured["inspection_date"] - origin
        ).dt.total_seconds().to_numpy() / 86400

        observed_sizes = measured["size_mm"].to_numpy(dtype=float)

        if len(np.unique(elapsed_days)) < minimum_measurements:
            result["forecast_status"] = "insufficient_distinct_dates"
            results.append(result)
            continue

        regression = linregress(elapsed_days, observed_sizes)

        if not np.isfinite(regression.stderr):
            result["forecast_status"] = "uncertainty_not_estimable"
            results.append(result)
            continue

        forecast_day = (
            elapsed_days.max() + forecast_horizon_days
        )

        predicted_size = (
            regression.intercept
            + regression.slope * forecast_day
        )

        residuals = (
            observed_sizes
            - (regression.intercept + regression.slope * elapsed_days)
        )

        degrees_of_freedom = len(measured) - 2
        residual_variance = (
            np.sum(residuals ** 2) / degrees_of_freedom
        )

        mean_elapsed = np.mean(elapsed_days)
        sum_squared_days = np.sum(
            (elapsed_days - mean_elapsed) ** 2
        )

        prediction_error = np.sqrt(
            residual_variance
            * (
                1
                + 1 / len(measured)
                + (forecast_day - mean_elapsed) ** 2
                / sum_squared_days
            )
        )

        critical_value = t.ppf(
            (1 + confidence_level) / 2,
            degrees_of_freedom,
        )

        margin = critical_value * prediction_error

        forecast_date = (
            origin
            + pd.to_timedelta(forecast_day, unit="D")
        )

        result.update({
            "forecast_date": forecast_date,
            "latest_size_mm": float(observed_sizes[-1]),
            "predicted_size_mm": float(predicted_size),
            "prediction_interval_lower_mm": float(
                predicted_size - margin
            ),
            "prediction_interval_upper_mm": float(
                predicted_size + margin
            ),
            "growth_rate_mm_per_day": float(regression.slope),
            "forecast_status": "statistical_extrapolation",
        })

        results.append(result)

    return pd.DataFrame(results)

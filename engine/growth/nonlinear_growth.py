
"""Fit quadratic trends to repeated railway defect-size measurements."""

import numpy as np
import pandas as pd


REQUIRED_COLUMNS = {
    "location_group_id",
    "inspection_date",
    "size_mm",
}


def analyse_quadratic_growth(
    data: pd.DataFrame,
    forecast_horizon_days: float = 90.0,
    minimum_measurements: int = 4,
) -> pd.DataFrame:
    """Fit a quadratic size trend independently for each matched location.

    Time is expressed in years from the first valid observation. The
    quadratic coefficient describes curvature; the derivative at the
    latest observation is the estimated instantaneous growth rate.

    Forecasts are statistical extrapolations, not engineering life
    estimates or safety predictions.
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

    if (
        records["size_mm"].notna()
        & sizes.isna()
    ).any():
        raise ValueError("Defect sizes contain invalid numeric values.")

    valid_sizes = sizes.dropna().to_numpy(dtype=float)

    if not np.isfinite(valid_sizes).all():
        raise ValueError("Defect sizes must contain finite values.")

    if (valid_sizes < 0).any():
        raise ValueError("Defect sizes cannot be negative.")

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
            "forecast_date": pd.NaT,
            "latest_size_mm": np.nan,
            "predicted_size_mm": np.nan,
            "quadratic_coefficient_mm_per_year_squared": np.nan,
            "growth_rate_at_latest_mm_per_year": np.nan,
            "linear_r_squared": np.nan,
            "quadratic_r_squared": np.nan,
            "r_squared_improvement": np.nan,
            "model_status": "insufficient_measurements",
        }

        if len(measured) < minimum_measurements:
            results.append(result)
            continue

        origin = measured["inspection_date"].iloc[0]

        elapsed_years = (
            measured["inspection_date"] - origin
        ).dt.total_seconds().to_numpy() / (86400.0 * 365.25)

        observed = measured["size_mm"].to_numpy(dtype=float)

        if len(np.unique(elapsed_years)) < minimum_measurements:
            result["model_status"] = "insufficient_distinct_dates"
            results.append(result)
            continue

        linear_design = np.column_stack((
            np.ones(len(elapsed_years)),
            elapsed_years,
        ))

        quadratic_design = np.column_stack((
            np.ones(len(elapsed_years)),
            elapsed_years,
            elapsed_years ** 2,
        ))

        linear_coef, _, linear_rank, _ = np.linalg.lstsq(
            linear_design,
            observed,
            rcond=None,
        )

        quadratic_coef, _, quadratic_rank, _ = np.linalg.lstsq(
            quadratic_design,
            observed,
            rcond=None,
        )

        if linear_rank < 2 or quadratic_rank < 3:
            result["model_status"] = "model_not_estimable"
            results.append(result)
            continue

        linear_predicted = linear_design @ linear_coef
        quadratic_predicted = quadratic_design @ quadratic_coef

        total_sum_squares = float(
            np.sum((observed - observed.mean()) ** 2)
        )

        if total_sum_squares == 0:
            linear_r_squared = 1.0
            quadratic_r_squared = 1.0
        else:
            linear_r_squared = 1.0 - float(
                np.sum((observed - linear_predicted) ** 2)
            ) / total_sum_squares

            quadratic_r_squared = 1.0 - float(
                np.sum((observed - quadratic_predicted) ** 2)
            ) / total_sum_squares

        latest_year = float(elapsed_years[-1])

        forecast_year = (
            latest_year + forecast_horizon_days / 365.25
        )

        predicted_size = float(
            quadratic_coef[0]
            + quadratic_coef[1] * forecast_year
            + quadratic_coef[2] * forecast_year ** 2
        )

        latest_rate = float(
            quadratic_coef[1]
            + 2.0 * quadratic_coef[2] * latest_year
        )

        forecast_date = origin + pd.to_timedelta(
            elapsed_years[-1] * 365.25
            + forecast_horizon_days,
            unit="D",
        )

        result.update({
            "forecast_date": forecast_date,
            "latest_size_mm": float(observed[-1]),
            "predicted_size_mm": predicted_size,
            "quadratic_coefficient_mm_per_year_squared": float(
                quadratic_coef[2]
            ),
            "growth_rate_at_latest_mm_per_year": latest_rate,
            "linear_r_squared": linear_r_squared,
            "quadratic_r_squared": quadratic_r_squared,
            "r_squared_improvement": (
                quadratic_r_squared - linear_r_squared
            ),
            "model_status": (
                "nonphysical_extrapolation"
                if predicted_size < 0
                else "quadratic_statistical_extrapolation"
            ),
        })

        results.append(result)

    return pd.DataFrame(results)

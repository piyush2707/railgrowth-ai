
"""Run rolling-origin backtests for railway defect-size forecasts."""

import numpy as np
import pandas as pd

from engine.prediction.forecast_analyzer import forecast_defect_growth


REQUIRED_COLUMNS = {
    "location_group_id",
    "inspection_date",
    "size_mm",
}


def run_historical_backtest(
    data: pd.DataFrame,
    minimum_training_measurements: int = 4,
    confidence_level: float = 0.95,
) -> pd.DataFrame:
    """Compare forecasts with later observed defect measurements.

    For each location, the model is fitted using earlier measurements
    and evaluated against the next available measurement. The training
    window expands after each evaluation.

    Only distinct inspection dates with valid defect-size measurements
    are included. At least four training measurements are required.

    Results are historical forecast comparisons, not evidence of
    operational safety or guaranteed future predictive performance.
    """
    if not isinstance(data, pd.DataFrame):
        raise TypeError("Backtest data must be a pandas DataFrame.")

    if data.empty:
        raise ValueError("Backtest data contains no records.")

    if (
        not isinstance(minimum_training_measurements, int)
        or isinstance(minimum_training_measurements, bool)
        or minimum_training_measurements < 4
    ):
        raise ValueError(
            "Minimum training measurements must be an integer of at least 4."
        )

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

    invalid_sizes = records["size_mm"].notna() & sizes.isna()

    if invalid_sizes.any():
        raise ValueError("Defect sizes contain invalid numeric values.")

    valid_sizes = sizes.dropna().to_numpy(dtype=float)

    if not np.isfinite(valid_sizes).all():
        raise ValueError("Defect sizes must contain finite values.")

    if (valid_sizes < 0).any():
        raise ValueError("Defect sizes cannot be negative.")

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
            .reset_index(drop=True)
        )

        for next_index in range(
            minimum_training_measurements,
            len(measured),
        ):
            training_data = measured.iloc[:next_index].copy()
            actual_record = measured.iloc[next_index]

            latest_training_date = training_data[
                "inspection_date"
            ].max()

            actual_date = actual_record["inspection_date"]

            horizon_days = (
                actual_date - latest_training_date
            ).total_seconds() / 86400

            if horizon_days <= 0:
                continue

            forecast = forecast_defect_growth(
                training_data,
                forecast_horizon_days=horizon_days,
                confidence_level=confidence_level,
                minimum_measurements=minimum_training_measurements,
            )

            forecast_record = forecast.iloc[0]

            results.append({
                "location_group_id": group_id,
                "training_measurement_count": len(training_data),
                "training_end_date": latest_training_date,
                "evaluation_date": actual_date,
                "forecast_horizon_days": horizon_days,
                "predicted_size_mm": forecast_record[
                    "predicted_size_mm"
                ],
                "actual_size_mm": float(actual_record["size_mm"]),
                "forecast_status": forecast_record["forecast_status"],
            })

    columns = [
        "location_group_id",
        "training_measurement_count",
        "training_end_date",
        "evaluation_date",
        "forecast_horizon_days",
        "predicted_size_mm",
        "actual_size_mm",
        "forecast_status",
    ]

    return pd.DataFrame(results, columns=columns)

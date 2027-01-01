
"""Evaluate statistical defect forecasts against observed measurements."""

import numpy as np
import pandas as pd


REQUIRED_COLUMNS = {
    "predicted_size_mm",
    "actual_size_mm",
}


def evaluate_forecasts(data: pd.DataFrame) -> dict:
    """Calculate forecast errors using actual observed defect sizes.

    Rows with missing forecast or actual measurements are excluded.
    MAPE is calculated only for observations with non-zero actual sizes.

    This evaluation measures historical forecast accuracy. It does not
    establish operational suitability or railway safety.
    """
    if not isinstance(data, pd.DataFrame):
        raise TypeError("Forecast evaluation data must be a pandas DataFrame.")

    if data.empty:
        raise ValueError("Forecast evaluation data contains no records.")

    missing = REQUIRED_COLUMNS - set(data.columns)

    if missing:
        names = ", ".join(sorted(missing))
        raise ValueError(f"Missing required columns: {names}")

    records = data.copy()

    numeric_columns = [
        "predicted_size_mm",
        "actual_size_mm",
    ]

    for column in numeric_columns:
        values = pd.to_numeric(records[column], errors="coerce")

        invalid = records[column].notna() & values.isna()

        if invalid.any():
            raise ValueError(
                f"Column '{column}' contains invalid numeric values."
            )

        if not np.isfinite(values.dropna().to_numpy(dtype=float)).all():
            raise ValueError(
                f"Column '{column}' must contain finite values."
            )

        records[column] = values

    for column in numeric_columns:
        if (records[column].dropna() < 0).any():
            raise ValueError(
                f"Column '{column}' cannot contain negative values."
            )

    valid = records.dropna(
        subset=["predicted_size_mm", "actual_size_mm"]
    ).copy()

    result = {
        "measurement_count": len(valid),
        "mae_mm": np.nan,
        "rmse_mm": np.nan,
        "mape_percent": np.nan,
        "evaluation_status": "insufficient_observations",
    }

    if valid.empty:
        return result

    errors = (
        valid["predicted_size_mm"].to_numpy(dtype=float)
        - valid["actual_size_mm"].to_numpy(dtype=float)
    )

    absolute_errors = np.abs(errors)

    mae = float(np.mean(absolute_errors))
    rmse = float(np.sqrt(np.mean(errors ** 2)))

    non_zero_actual = valid["actual_size_mm"] != 0

    if non_zero_actual.any():
        percentage_errors = (
            absolute_errors[non_zero_actual.to_numpy()]
            / valid.loc[non_zero_actual, "actual_size_mm"].to_numpy(
                dtype=float
            )
        ) * 100

        mape = float(np.mean(percentage_errors))
    else:
        mape = np.nan

    result.update({
        "mae_mm": mae,
        "rmse_mm": rmse,
        "mape_percent": mape,
        "evaluation_status": "evaluated",
    })

    return result

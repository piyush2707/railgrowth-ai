
"""Generate performance reports from historical forecast backtests."""

import pandas as pd

from engine.prediction.forecast_evaluator import evaluate_forecasts


REQUIRED_COLUMNS = {
    "location_group_id",
    "predicted_size_mm",
    "actual_size_mm",
}


def generate_backtest_report(data: pd.DataFrame) -> dict:
    """Generate overall and per-location forecast performance metrics.

    The report uses only valid forecast-versus-observation pairs.
    Locations without valid pairs are excluded from per-location
    metric calculations.

    Results describe historical performance and do not establish
    operational suitability or railway safety.
    """
    if not isinstance(data, pd.DataFrame):
        raise TypeError("Backtest results must be a pandas DataFrame.")

    if data.empty:
        raise ValueError("Backtest results contain no records.")

    missing = REQUIRED_COLUMNS - set(data.columns)

    if missing:
        names = ", ".join(sorted(missing))
        raise ValueError(f"Missing required columns: {names}")

    if data["location_group_id"].isna().any():
        raise ValueError("Location group IDs cannot be missing.")

    overall = evaluate_forecasts(data)

    location_results = []

    for location_id, group in data.groupby(
        "location_group_id",
        sort=True,
    ):
        metrics = evaluate_forecasts(group)

        location_results.append({
            "location_group_id": location_id,
            **metrics,
        })

    return {
        "overall": overall,
        "by_location": pd.DataFrame(location_results),
    }

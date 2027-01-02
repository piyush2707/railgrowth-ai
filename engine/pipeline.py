
"""Coordinate the complete RailGrowth AI analytical pipeline."""

from pathlib import Path

import pandas as pd

from engine.explainability import explain_priority_results
from engine.growth import (
    analyse_defect_growth,
    analyse_quadratic_growth,
    analyse_traffic_normalized_growth,
)
from engine.ingestion import load_inspection_data
from engine.matching import assign_location_groups
from engine.prediction import (
    calculate_traffic_exposure,
    forecast_defect_growth,
    generate_backtest_report,
    run_historical_backtest,
)
from engine.preprocessing import preprocess_inspection_data
from engine.risk import calculate_priority_index
from engine.uncertainty import estimate_growth_uncertainty


def run_analysis(
    file_path: str | Path,
    size_reference_mm: float,
    growth_reference_mm_per_year: float,
    chainage_tolerance_m: float = 1.0,
    confidence_level: float = 0.95,
    forecast_horizon_days: float = 90.0,
) -> dict[str, pd.DataFrame | dict]:
    """Run growth analysis, nonlinear fitting and forecasting.

    Engineering reference values must be approved by qualified
    railway engineering personnel.

    Traffic exposure retains its source-defined unit. Traffic-
    normalized growth is a descriptive ratio, not a causal model.

    Linear and quadratic forecasts are statistical extrapolations.
    Neither is a validated prediction of rail failure or remaining
    service life.
    """
    raw_data = load_inspection_data(file_path)
    cleaned_data = preprocess_inspection_data(raw_data)

    matched_data = assign_location_groups(
        cleaned_data,
        chainage_tolerance_m=chainage_tolerance_m,
    )

    matched_data = calculate_traffic_exposure(matched_data)

    growth_results = analyse_defect_growth(matched_data)

    traffic_growth_results = analyse_traffic_normalized_growth(
        matched_data
    )

    traffic_columns = [
        "location_group_id",
        "traffic_exposure_change",
        "growth_per_traffic_unit",
        "traffic_growth_status",
    ]

    growth_results = growth_results.merge(
        traffic_growth_results[traffic_columns],
        on="location_group_id",
        how="left",
        validate="one_to_one",
    )

    uncertainty_results = estimate_growth_uncertainty(
        matched_data,
        confidence_level=confidence_level,
    )

    forecast_results = forecast_defect_growth(
        matched_data,
        forecast_horizon_days=forecast_horizon_days,
        confidence_level=confidence_level,
    )

    quadratic_results = analyse_quadratic_growth(
        matched_data,
        forecast_horizon_days=forecast_horizon_days,
    )

    quadratic_columns = quadratic_results.drop(
        columns=[
            "forecast_horizon_days",
            "measurement_count",
        ]
    ).rename(
        columns={
            "forecast_date": "quadratic_forecast_date",
            "latest_size_mm": "quadratic_latest_size_mm",
            "predicted_size_mm": "quadratic_predicted_size_mm",
        }
    )

    forecast_results = forecast_results.merge(
        quadratic_columns,
        on="location_group_id",
        how="left",
        validate="one_to_one",
    )

    backtest_results = run_historical_backtest(
        matched_data,
        confidence_level=confidence_level,
    )

    backtest_report = (
        generate_backtest_report(backtest_results)
        if not backtest_results.empty
        else {
            "overall": {
                "measurement_count": 0,
                "mae_mm": float("nan"),
                "rmse_mm": float("nan"),
                "mape_percent": float("nan"),
                "evaluation_status": "insufficient_observations",
            },
            "by_location": pd.DataFrame(),
        }
    )

    combined_results = growth_results.merge(
        uncertainty_results,
        on="location_group_id",
        how="left",
        validate="one_to_one",
    )

    priority_results = calculate_priority_index(
        combined_results,
        size_reference_mm=size_reference_mm,
        growth_reference_mm_per_year=growth_reference_mm_per_year,
    )

    explained_results = explain_priority_results(priority_results)

    return {
        "inspections": matched_data,
        "growth": growth_results,
        "uncertainty": uncertainty_results,
        "forecasts": forecast_results,
        "backtest": backtest_results,
        "backtest_report": backtest_report,
        "priority": explained_results,
    }


"""Edge-case tests for quadratic defect-growth analysis."""

import numpy as np
import pandas as pd
import pytest

from engine.growth.nonlinear_growth import analyse_quadratic_growth


def make_history(days, sizes):
    """Create inspection records from elapsed days."""
    origin = pd.Timestamp("2025-01-01")

    return pd.DataFrame({
        "location_group_id": ["LOC-EDGE"] * len(days),
        "inspection_date": [
            origin + pd.Timedelta(days=day)
            for day in days
        ],
        "size_mm": sizes,
    })


def test_flat_measurements_produce_zero_growth():
    data = make_history(
        [0, 100, 250, 400, 700],
        [3.5, 3.5, 3.5, 3.5, 3.5],
    )

    result = analyse_quadratic_growth(data)
    row = result.iloc[0]

    assert row["model_status"] == (
        "quadratic_statistical_extrapolation"
    )
    assert row["quadratic_coefficient_mm_per_year_squared"] == (
        pytest.approx(0.0, abs=1e-8)
    )
    assert row["growth_rate_at_latest_mm_per_year"] == (
        pytest.approx(0.0, abs=1e-8)
    )
    assert row["predicted_size_mm"] == pytest.approx(3.5)


def test_linear_measurements_do_not_create_false_curvature():
    days = np.array([0, 100, 250, 400, 700], dtype=float)
    elapsed_years = days / 365.25
    sizes = 2.0 + 0.5 * elapsed_years

    data = make_history(days, sizes)

    result = analyse_quadratic_growth(data)
    row = result.iloc[0]

    assert row["model_status"] == (
        "quadratic_statistical_extrapolation"
    )
    assert row["quadratic_coefficient_mm_per_year_squared"] == (
        pytest.approx(0.0, abs=1e-8)
    )
    assert row["growth_rate_at_latest_mm_per_year"] == (
        pytest.approx(0.5, abs=1e-8)
    )
    assert row["r_squared_improvement"] == (
        pytest.approx(0.0, abs=1e-8)
    )


def test_irregular_inspection_intervals_are_handled_correctly():
    days = np.array([0, 45, 190, 410, 800], dtype=float)
    elapsed_years = days / 365.25
    sizes = (
        1.5
        + 0.25 * elapsed_years
        + 0.15 * elapsed_years ** 2
    )

    data = make_history(days, sizes)

    result = analyse_quadratic_growth(
        data,
        forecast_horizon_days=120,
    )
    row = result.iloc[0]

    expected_year = 800 / 365.25 + 120 / 365.25
    expected_size = (
        1.5
        + 0.25 * expected_year
        + 0.15 * expected_year ** 2
    )

    assert row["model_status"] == (
        "quadratic_statistical_extrapolation"
    )
    assert row["quadratic_coefficient_mm_per_year_squared"] == (
        pytest.approx(0.15, abs=1e-7)
    )
    assert row["predicted_size_mm"] == (
        pytest.approx(expected_size, abs=1e-7)
    )


def test_unsorted_inspection_records_produce_same_result():
    days = [0, 100, 250, 400, 700]
    elapsed_years = np.array(days, dtype=float) / 365.25
    sizes = (
        2.0
        + 0.3 * elapsed_years
        + 0.2 * elapsed_years ** 2
    )

    ordered = make_history(days, sizes)

    unsorted = ordered.iloc[::-1].reset_index(drop=True)

    ordered_result = analyse_quadratic_growth(ordered)
    unsorted_result = analyse_quadratic_growth(unsorted)

    ordered_row = ordered_result.iloc[0]
    unsorted_row = unsorted_result.iloc[0]

    assert unsorted_row["measurement_count"] == 5

    assert unsorted_row["quadratic_coefficient_mm_per_year_squared"] == (
        pytest.approx(
            ordered_row["quadratic_coefficient_mm_per_year_squared"],
            abs=1e-8,
        )
    )

    assert unsorted_row["predicted_size_mm"] == (
        pytest.approx(
            ordered_row["predicted_size_mm"],
            abs=1e-8,
        )
    )

    assert unsorted_row["growth_rate_at_latest_mm_per_year"] == (
        pytest.approx(
            ordered_row["growth_rate_at_latest_mm_per_year"],
            abs=1e-8,
        )
    )

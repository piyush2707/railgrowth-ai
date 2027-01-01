
"""Tests for historical forecast evaluation."""

import numpy as np
import pandas as pd
import pytest

from engine.prediction import evaluate_forecasts


@pytest.fixture
def evaluation_data():
    return pd.DataFrame({
        "predicted_size_mm": [3.0, 4.0, 5.0],
        "actual_size_mm": [2.0, 4.0, 6.0],
    })


def test_evaluation_returns_expected_metrics(evaluation_data):
    result = evaluate_forecasts(evaluation_data)

    assert result["evaluation_status"] == "evaluated"
    assert result["measurement_count"] == 3

    assert result["mae_mm"] == pytest.approx(2 / 3)
    assert result["rmse_mm"] == pytest.approx(np.sqrt(2 / 3))
    assert result["mape_percent"] == pytest.approx(
        (50 + 0 + 100 / 6) / 3
    )


def test_perfect_forecasts_have_zero_errors():
    data = pd.DataFrame({
        "predicted_size_mm": [2.0, 3.0, 4.0],
        "actual_size_mm": [2.0, 3.0, 4.0],
    })

    result = evaluate_forecasts(data)

    assert result["mae_mm"] == 0
    assert result["rmse_mm"] == 0
    assert result["mape_percent"] == 0


def test_missing_measurements_are_excluded():
    data = pd.DataFrame({
        "predicted_size_mm": [3.0, np.nan, 5.0],
        "actual_size_mm": [2.0, 4.0, np.nan],
    })

    result = evaluate_forecasts(data)

    assert result["measurement_count"] == 1
    assert result["mae_mm"] == pytest.approx(1.0)


def test_empty_valid_pairs_return_insufficient_status():
    data = pd.DataFrame({
        "predicted_size_mm": [np.nan, 3.0],
        "actual_size_mm": [2.0, np.nan],
    })

    result = evaluate_forecasts(data)

    assert result["measurement_count"] == 0
    assert result["evaluation_status"] == (
        "insufficient_observations"
    )
    assert np.isnan(result["mae_mm"])
    assert np.isnan(result["rmse_mm"])


def test_zero_actual_size_is_excluded_from_mape():
    data = pd.DataFrame({
        "predicted_size_mm": [1.0, 4.0],
        "actual_size_mm": [0.0, 2.0],
    })

    result = evaluate_forecasts(data)

    assert result["mae_mm"] == pytest.approx(1.5)
    assert result["mape_percent"] == pytest.approx(100.0)


def test_all_zero_actual_sizes_make_mape_unavailable():
    data = pd.DataFrame({
        "predicted_size_mm": [1.0, 2.0],
        "actual_size_mm": [0.0, 0.0],
    })

    result = evaluate_forecasts(data)

    assert result["evaluation_status"] == "evaluated"
    assert np.isnan(result["mape_percent"])


def test_invalid_predicted_size_is_rejected():
    data = pd.DataFrame({
        "predicted_size_mm": ["unknown"],
        "actual_size_mm": [2.0],
    })

    with pytest.raises(ValueError, match="invalid numeric values"):
        evaluate_forecasts(data)


def test_invalid_actual_size_is_rejected():
    data = pd.DataFrame({
        "predicted_size_mm": [2.0],
        "actual_size_mm": ["unknown"],
    })

    with pytest.raises(ValueError, match="invalid numeric values"):
        evaluate_forecasts(data)


def test_negative_predicted_size_is_rejected():
    data = pd.DataFrame({
        "predicted_size_mm": [-1.0],
        "actual_size_mm": [2.0],
    })

    with pytest.raises(ValueError, match="negative values"):
        evaluate_forecasts(data)


def test_negative_actual_size_is_rejected():
    data = pd.DataFrame({
        "predicted_size_mm": [2.0],
        "actual_size_mm": [-1.0],
    })

    with pytest.raises(ValueError, match="negative values"):
        evaluate_forecasts(data)


def test_infinite_measurement_is_rejected():
    data = pd.DataFrame({
        "predicted_size_mm": [np.inf],
        "actual_size_mm": [2.0],
    })

    with pytest.raises(ValueError, match="finite values"):
        evaluate_forecasts(data)


def test_missing_required_column_is_rejected():
    data = pd.DataFrame({
        "predicted_size_mm": [2.0],
    })

    with pytest.raises(ValueError, match="Missing required columns"):
        evaluate_forecasts(data)


def test_non_dataframe_input_is_rejected():
    with pytest.raises(TypeError, match="pandas DataFrame"):
        evaluate_forecasts([])


def test_empty_dataframe_is_rejected():
    with pytest.raises(ValueError, match="no records"):
        evaluate_forecasts(pd.DataFrame())

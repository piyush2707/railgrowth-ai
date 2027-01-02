"""Tests for AICc-based growth model comparison."""

import numpy as np
import pytest

from engine.growth.model_comparison import compare_growth_models


def test_quadratic_model_is_preferred_for_strong_curvature():
    observed = np.array([0, 1, 4, 9, 16, 25, 36, 49], dtype=float)

    linear_predicted = np.array(
        [3, 8, 13, 18, 23, 28, 33, 38],
        dtype=float,
    )

    quadratic_predicted = observed.copy()

    result = compare_growth_models(
        observed,
        linear_predicted,
        quadratic_predicted,
    )

    assert result["preferred_model"] == "quadratic"
    assert result["comparison_status"] == "compared"
    assert result["quadratic_aicc"] < result["linear_aicc"]


def test_linear_model_is_preferred_when_predictions_are_identical():
    observed = np.array([2, 3, 4, 5, 6, 7], dtype=float)

    predicted = np.array(
        [2.1, 3.1, 3.9, 5.1, 5.9, 7.1],
        dtype=float,
    )

    result = compare_growth_models(
        observed,
        predicted,
        predicted,
    )

    assert result["preferred_model"] == "linear"
    assert result["comparison_status"] == "compared"
    assert result["linear_aicc"] < result["quadratic_aicc"]


def test_aicc_difference_is_quadratic_minus_linear():
    observed = np.array([1, 2, 3, 4, 5, 6], dtype=float)

    linear = np.array([1.1, 1.9, 3.1, 3.9, 5.1, 5.9])
    quadratic = np.array([1, 2, 3, 4, 5, 6], dtype=float)

    result = compare_growth_models(observed, linear, quadratic)

    assert result["aicc_difference_quadratic_minus_linear"] == (
        pytest.approx(
            result["quadratic_aicc"] - result["linear_aicc"]
        )
    )


def test_fewer_than_six_measurements_returns_insufficient_status():
    observed = [1, 2, 3, 4, 5]
    predicted = [1, 2, 3, 4, 5]

    result = compare_growth_models(
        observed,
        predicted,
        predicted,
    )

    assert result["sample_count"] == 5
    assert result["preferred_model"] == "insufficient_sample_size"
    assert result["comparison_status"] == "insufficient_sample_size"
    assert np.isnan(result["linear_aicc"])
    assert np.isnan(result["quadratic_aicc"])


def test_six_measurements_are_sufficient_for_comparison():
    observed = np.array([1, 2, 3, 4, 5, 6], dtype=float)
    predicted = observed + 0.1

    result = compare_growth_models(
        observed,
        predicted,
        predicted,
    )

    assert result["sample_count"] == 6
    assert result["comparison_status"] == "compared"


def test_rejects_empty_observations():
    with pytest.raises(ValueError, match="at least one observation"):
        compare_growth_models([], [], [])


def test_rejects_mismatched_array_lengths():
    with pytest.raises(ValueError, match="same number of values"):
        compare_growth_models(
            [1, 2, 3, 4, 5, 6],
            [1, 2, 3, 4, 5, 6],
            [1, 2, 3, 4, 5],
        )


@pytest.mark.parametrize(
    "invalid_values",
    [
        [1, 2, np.nan, 4, 5, 6],
        [1, 2, np.inf, 4, 5, 6],
        [1, 2, -np.inf, 4, 5, 6],
    ],
)
def test_rejects_non_finite_observations(invalid_values):
    with pytest.raises(ValueError, match="finite values"):
        compare_growth_models(
            invalid_values,
            [1, 2, 3, 4, 5, 6],
            [1, 2, 3, 4, 5, 6],
        )


def test_rejects_non_numeric_values():
    with pytest.raises(ValueError, match="numeric values"):
        compare_growth_models(
            [1, 2, "invalid", 4, 5, 6],
            [1, 2, 3, 4, 5, 6],
            [1, 2, 3, 4, 5, 6],
        )


def test_rejects_multidimensional_inputs():
    with pytest.raises(ValueError, match="one-dimensional"):
        compare_growth_models(
            [[1, 2], [3, 4], [5, 6]],
            [1, 2, 3, 4, 5, 6],
            [1, 2, 3, 4, 5, 6],
        )


def test_result_contains_expected_fields():
    values = np.array([1, 2, 3, 4, 5, 6], dtype=float)

    result = compare_growth_models(
        values,
        values + 0.1,
        values + 0.2,
    )

    expected_fields = {
        "sample_count",
        "linear_aicc",
        "quadratic_aicc",
        "aicc_difference_quadratic_minus_linear",
        "preferred_model",
        "comparison_status",
    }

    assert set(result.keys()) == expected_fields

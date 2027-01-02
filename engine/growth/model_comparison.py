"""Complexity-aware comparison of linear and quadratic growth models."""

import numpy as np


def compare_growth_models(
    observed,
    linear_predicted,
    quadratic_predicted,
):
    """Compare linear and quadratic predictions using corrected AIC.

    AICc penalizes additional model parameters and is useful for
    comparing models on small datasets when sufficient observations
    are available.

    The residual variance is counted as an additional parameter.
    Linear models use two regression parameters; quadratic models
    use three.

    Returns a dictionary containing AICc scores, their difference,
    preferred model, and comparison status.

    This is a statistical comparison, not validation of a physical
    crack-growth mechanism or a railway safety prediction.
    """
    arrays = []

    for name, values in (
        ("observed", observed),
        ("linear_predicted", linear_predicted),
        ("quadratic_predicted", quadratic_predicted),
    ):
        try:
            values = np.asarray(values, dtype=float)
        except (TypeError, ValueError) as exc:
            raise ValueError(
                f"{name} must contain numeric values."
            ) from exc

        if values.ndim != 1:
            raise ValueError(
                f"{name} must be a one-dimensional sequence."
            )

        if not np.isfinite(values).all():
            raise ValueError(
                f"{name} must contain only finite values."
            )

        arrays.append(values)

    observed, linear_predicted, quadratic_predicted = arrays

    if len(observed) == 0:
        raise ValueError(
            "Model comparison requires at least one observation."
        )

    if (
        len(linear_predicted) != len(observed)
        or len(quadratic_predicted) != len(observed)
    ):
        raise ValueError(
            "All model inputs must contain the same number of values."
        )

    sample_count = len(observed)

    # Quadratic AICc requires more than five observations because
    # its parameter count, including residual variance, is four.
    if sample_count < 6:
        return {
            "sample_count": sample_count,
            "linear_aicc": np.nan,
            "quadratic_aicc": np.nan,
            "aicc_difference_quadratic_minus_linear": np.nan,
            "preferred_model": "insufficient_sample_size",
            "comparison_status": "insufficient_sample_size",
        }

    def calculate_aicc(actual, predicted, regression_parameters):
        """Calculate AICc from residual sum of squares."""
        n = len(actual)

        # Include the estimated residual variance parameter.
        parameter_count = regression_parameters + 1

        if n <= parameter_count + 1:
            return np.nan

        residual_sum_squares = float(
            np.sum((actual - predicted) ** 2)
        )

        # Protect against logarithm of zero for a perfect fit.
        residual_sum_squares = max(
            residual_sum_squares,
            np.finfo(float).tiny,
        )

        aic = (
            n * np.log(residual_sum_squares / n)
            + 2 * parameter_count
        )

        correction = (
            2
            * parameter_count
            * (parameter_count + 1)
            / (n - parameter_count - 1)
        )

        return float(aic + correction)

    linear_aicc = calculate_aicc(
        observed,
        linear_predicted,
        regression_parameters=2,
    )

    quadratic_aicc = calculate_aicc(
        observed,
        quadratic_predicted,
        regression_parameters=3,
    )

    if (
        not np.isfinite(linear_aicc)
        or not np.isfinite(quadratic_aicc)
    ):
        difference = np.nan
        preferred_model = "insufficient_sample_size"
        comparison_status = "insufficient_sample_size"

    else:
        difference = quadratic_aicc - linear_aicc

        if abs(difference) < 1e-9:
            preferred_model = "no_clear_preference"
        elif difference < 0:
            preferred_model = "quadratic"
        else:
            preferred_model = "linear"

        comparison_status = "compared"

    return {
        "sample_count": sample_count,
        "linear_aicc": linear_aicc,
        "quadratic_aicc": quadratic_aicc,
        "aicc_difference_quadratic_minus_linear": difference,
        "preferred_model": preferred_model,
        "comparison_status": comparison_status,
    }

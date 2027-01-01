
"""Explain the components of railway maintenance priority scores."""

import numpy as np
import pandas as pd


REQUIRED_COLUMNS = {
    "location_group_id",
    "size_component",
    "growth_component",
    "priority_index",
    "priority_status",
}


def explain_priority_results(data: pd.DataFrame) -> pd.DataFrame:
    """Add readable explanations to calculated priority results.

    Contributions follow the equal-weight screening formula:
    each component contributes up to 50 points.

    These explanations describe the calculation. They do not
    establish defect causes or determine whether a rail is safe.
    """
    if not isinstance(data, pd.DataFrame):
        raise TypeError("Priority results must be a pandas DataFrame.")

    if data.empty:
        raise ValueError("Priority results contain no records.")

    missing = REQUIRED_COLUMNS - set(data.columns)

    if missing:
        names = ", ".join(sorted(missing))
        raise ValueError(f"Missing required columns: {names}")

    result = data.copy()

    if result["location_group_id"].isna().any():
        raise ValueError("Location group IDs cannot be missing.")

    if result["location_group_id"].duplicated().any():
        raise ValueError("Location group IDs must be unique.")

    numeric_columns = [
        "size_component",
        "growth_component",
        "priority_index",
    ]

    for column in numeric_columns:
        values = pd.to_numeric(result[column], errors="coerce")

        invalid = result[column].notna() & values.isna()

        if invalid.any():
            raise ValueError(
                f"Column '{column}' contains invalid numeric values."
            )

        finite_values = values.dropna().to_numpy(dtype=float)

        if not np.isfinite(finite_values).all():
            raise ValueError(
                f"Column '{column}' must contain finite values."
            )

        result[column] = values

    result["size_contribution_points"] = (
        result["size_component"] * 50
    )

    result["growth_contribution_points"] = (
        result["growth_component"] * 50
    )

    explanations = []

    for _, row in result.iterrows():
        if row["priority_status"] != "screening_index_available":
            explanations.append(
                "Insufficient measurement data. "
                "A complete priority screening score is unavailable."
            )
            continue

        size_points = row["size_contribution_points"]
        growth_points = row["growth_contribution_points"]

        if size_points > growth_points:
            leading_factor = "measured defect size"
        elif growth_points > size_points:
            leading_factor = "observed growth rate"
        else:
            leading_factor = "measured defect size and observed growth rate equally"

        explanations.append(
            f"The screening score is influenced most by {leading_factor}. "
            f"Defect-size contribution: {size_points:.1f} points; "
            f"growth contribution: {growth_points:.1f} points."
        )

    result["priority_explanation"] = explanations

    return result

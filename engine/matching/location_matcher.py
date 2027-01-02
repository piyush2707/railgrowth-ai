
"""Match repeated USFD observations by physical rail location."""

import math

import pandas as pd


LOCATION_COLUMNS = [
    "section_id",
    "track_id",
    "rail_id",
    "rail_side",
    "weld_id",
    "defect_type",
]


def assign_location_groups(
    data: pd.DataFrame,
    chainage_tolerance_m: float = 1.0,
) -> pd.DataFrame:
    """Assign stable group identifiers to observations at nearby locations.

    Records are grouped using railway identity fields and chainage.
    Each group is constrained to a chainage range no wider than the
    configured tolerance.

    Source defect IDs are retained but are not used as the sole basis
    for physical-location matching.
    """
    if not isinstance(data, pd.DataFrame):
        raise TypeError("Inspection data must be a pandas DataFrame.")

    if data.empty:
        raise ValueError("Inspection data contains no records.")

    if (
        not isinstance(chainage_tolerance_m, (int, float))
        or isinstance(chainage_tolerance_m, bool)
        or not math.isfinite(chainage_tolerance_m)
        or chainage_tolerance_m <= 0
    ):
        raise ValueError("Chainage tolerance must be a positive number.")

    required = {
        *LOCATION_COLUMNS,
        "chainage_m",
        "inspection_date",
        "inspection_id",
    }
    missing = required - set(data.columns)

    if missing:
        names = ", ".join(sorted(missing))
        raise ValueError(f"Missing required columns: {names}")

    result = data.copy()

    if result["chainage_m"].isna().any():
        raise ValueError("Chainage cannot be missing for location matching.")

    if result["inspection_date"].isna().any():
        raise ValueError("Inspection dates cannot be missing.")

    if result["inspection_id"].isna().any():
        raise ValueError("Inspection IDs cannot be missing.")

    if (result["chainage_m"] < 0).any():
        raise ValueError("Chainage cannot be negative.")

    if result["inspection_id"].duplicated().any():
        raise ValueError("Inspection IDs must be unique.")

    for column in LOCATION_COLUMNS:
        result[column] = result[column].fillna("").astype(str).str.strip()

    result["inspection_date"] = pd.to_datetime(
        result["inspection_date"],
        errors="raise",
    )

    result = result.sort_values(
        LOCATION_COLUMNS + ["chainage_m", "inspection_date", "inspection_id"],
        kind="stable",
    ).copy()

    result["location_group_id"] = pd.Series(
        index=result.index,
        dtype="string",
    )

    group_number = 0

    for _, subset in result.groupby(
        LOCATION_COLUMNS,
        dropna=False,
        sort=False,
    ):
        current_indices = []
        group_start = None
        dates_in_group = set()

        for index, row in subset.iterrows():
            chainage = float(row["chainage_m"])
            inspection_date = row["inspection_date"]

            starts_new_group = (
                group_start is None
                or chainage - group_start > chainage_tolerance_m
                or inspection_date in dates_in_group
            )

            if starts_new_group:
                if current_indices:
                    group_number += 1
                    result.loc[
                        current_indices,
                        "location_group_id",
                    ] = f"LOC-{group_number:06d}"

                current_indices = []
                group_start = chainage
                dates_in_group = set()

            current_indices.append(index)
            dates_in_group.add(inspection_date)

        if current_indices:
            group_number += 1
            result.loc[
                current_indices,
                "location_group_id",
            ] = f"LOC-{group_number:06d}"

    return result.sort_index()


from pathlib import Path

import pandas as pd

from engine.pipeline import run_analysis


def test_pipeline_generates_historical_backtest_report(tmp_path: Path):
    records = []

    inspection_dates = pd.date_range(
        start="2024-01-01",
        periods=6,
        freq="90D",
    )

    defect_sizes = [1.5, 1.8, 2.1, 2.5, 2.9, 3.4]

    for index, (date, size) in enumerate(
        zip(inspection_dates, defect_sizes),
        start=1,
    ):
        records.append(
            {
                "inspection_id": f"TEST-{index:03d}",
                "inspection_date": date.strftime("%Y-%m-%d"),
                "section_id": "TEST-SECTION",
                "track_id": "UP",
                "chainage_m": 1500.0,
                "rail_id": "TEST-RAIL-001",
                "rail_type": "60kg",
                "rail_side": "left",
                "weld_id": "TEST-WELD-001",
                "defect_id": "TEST-DEFECT-001",
                "defect_type": "transverse_fissure",
                "size_mm": size,
                "signal_amplitude": 30.0 + index,
                "amplitude_unit": "dB",
                "axle_load_tonnes": 22.5,
                "cumulative_gross_tonnage": 100.0 + index * 20,
                "inspection_run": index,
                "source_reference": "SYNTHETIC-TEST",
            }
        )

    input_file = tmp_path / "historical_inspections.csv"

    pd.DataFrame(records).to_csv(
        input_file,
        index=False,
    )

    results = run_analysis(
        file_path=input_file,
        size_reference_mm=10.0,
        growth_reference_mm_per_year=5.0,
    )

    backtest = results["backtest"]
    report = results["backtest_report"]

    assert not backtest.empty
    assert report["overall"]["measurement_count"] > 0
    assert report["overall"]["evaluation_status"] == "evaluated"

    assert len(report["by_location"]) == 1
    assert (
        report["by_location"].iloc[0]["measurement_count"]
        == len(backtest)
    )

    assert backtest["predicted_size_mm"].notna().all()
    assert backtest["actual_size_mm"].notna().all()

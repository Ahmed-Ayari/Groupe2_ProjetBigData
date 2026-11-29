"""Reproduce a linear held-out estimate from calibration runs without changing decisions."""
from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "results" / "runs.csv"
FINAL_BY_LOT = ROOT / "results" / "final_by_lot.csv"
OUTPUT = ROOT / "results" / "post_hoc_linear.json"


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _median(values: list[float]) -> float:
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[middle]
    return (ordered[middle - 1] + ordered[middle]) / 2


def _fit_linear(points: list[tuple[float, float]]) -> tuple[float, float]:
    mean_x = sum(x for x, _ in points) / len(points)
    mean_y = sum(y for _, y in points) / len(points)
    denominator = sum((x - mean_x) ** 2 for x, _ in points)
    if denominator == 0:
        raise ValueError("calibration lots have no volume variation")
    slope = sum((x - mean_x) * (y - mean_y) for x, y in points) / denominator
    return mean_y - slope * mean_x, slope


def _valid_run(row: dict[str, str]) -> bool:
    return (
        row["dataset"] == "ukdale"
        and row["workload"] == "A"
        and row["scope"] == "raw"
        and row["stop_after"] == "write"
        and row["status"] == "OK"
        and row["engine"] == "spark"
    )


def main() -> None:
    runs = [row for row in _read_csv(RUNS) if _valid_run(row)]
    calibration_by_p: dict[str, dict[str, list[dict[str, str]]]] = defaultdict(
        lambda: defaultdict(list)
    )

    for row in runs:
        if row["split"] != "calibration":
            continue
        method = "B1" if row["p"] == "1" else "GRID"
        if row["method"] == method:
            calibration_by_p[row["p"]][row["lot_id"]].append(row)

    models: dict[str, dict[str, float | int | list[str]]] = {}
    skipped: dict[str, str] = {}
    for p, lots in sorted(calibration_by_p.items(), key=lambda item: int(item[0])):
        if len(lots) < 3:
            skipped[p] = f"Only {len(lots)} calibration lots have eligible runs; 3 are required."
            continue
        points = []
        for lot_id, rows in sorted(lots.items()):
            source_bytes = {int(row["source_bytes"]) for row in rows}
            if len(source_bytes) != 1:
                raise ValueError(f"{lot_id} has inconsistent source_bytes")
            points.append(
                (
                    float(next(iter(source_bytes))),
                    sum(float(row["duration_s"]) for row in rows) / len(rows),
                )
            )
        intercept, slope = _fit_linear(points)
        models[p] = {
            "intercept_seconds": intercept,
            "slope_seconds_per_byte": slope,
            "calibration_lots": sorted(lots),
        }

    if "1" not in models:
        raise ValueError("p=1 requires three eligible B1 calibration lots")

    target_rows = [
        row
        for row in runs
        if row["method"] == "B4"
        and row["lot_id"] == "test_3"
        and row["p"] == "1"
        and row["split"] == "test"
    ]
    if not target_rows:
        raise ValueError("no eligible B4 p=1 test_3 measurements found")
    target_bytes = {int(row["source_bytes"]) for row in target_rows}
    if len(target_bytes) != 1:
        raise ValueError("test_3 has inconsistent source_bytes")
    measured = _median([float(row["duration_s"]) for row in target_rows])
    model = models["1"]
    predicted = float(model["intercept_seconds"]) + float(model["slope_seconds_per_byte"]) * next(iter(target_bytes))

    loglinear_rows = [
        row
        for row in _read_csv(FINAL_BY_LOT)
        if row["lot"] == "test_3" and row["scenario"] == "moderate" and row["method"] == "B3"
    ]
    if len(loglinear_rows) != 1:
        raise ValueError("expected one moderate B3 log-linear test_3 result")
    loglinear = loglinear_rows[0]
    loglinear_error_pct = (float(loglinear["T_hat"]) - float(loglinear["median_T"])) / float(loglinear["median_T"]) * 100

    result = {
        "analysis": "post-hoc linear fit; no measurements, decisions, or result tables are modified",
        "source": "results/runs.csv",
        "linear_model_data": "B1 Spark raw workload-A write runs on calibration lots, grouped by lot mean",
        "models_by_p": models,
        "skipped_p": skipped,
        "test_3_p1": {
            "comparison_method": "B4",
            "predicted_seconds": predicted,
            "measured_median_seconds": measured,
            "relative_error_percent": (predicted - measured) / measured * 100,
            "displayed_value_error_percent": (
                (round(predicted, 1) - round(measured, 1)) / round(measured, 1) * 100
            ),
            "measurement_count": len(target_rows),
        },
        "loglinear_comparison": {
            "source": "results/final_by_lot.csv",
            "method": loglinear["method"],
            "scenario": loglinear["scenario"],
            "predicted_seconds": float(loglinear["T_hat"]),
            "measured_median_seconds": float(loglinear["median_T"]),
            "relative_error_percent": loglinear_error_pct,
        },
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(
        f"test_3 p=1: linear predicted {predicted:.1f} s vs measured {measured:.1f} s "
        f"({(round(predicted, 1) - round(measured, 1)) / round(measured, 1) * 100:.1f}% using displayed values; "
        f"{result['test_3_p1']['relative_error_percent']:.1f}% unrounded)"
    )
    print(f"log-linear comparison error: {loglinear_error_pct:.1f}%")
    print(f"saved {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

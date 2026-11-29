"""Summarize system-wide CPU utilization sampled during Spark p=1 UK-DALE runs."""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "results" / "runs.csv"
HARDWARE = ROOT / "environment" / "hardware.json"
OUTPUT = ROOT / "results" / "cpu_usage.json"


def main() -> None:
    with RUNS.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    selected = [
        row
        for row in rows
        if row["engine"] == "spark"
        and row["dataset"] == "ukdale"
        and row["workload"] == "A"
        and row["scope"] == "raw"
        and row["stop_after"] == "write"
        and row["status"] == "OK"
        and row["p"] == "1"
        and row["cpu_mean_pct"].strip()
    ]
    if not selected:
        raise ValueError("no eligible Spark p=1 CPU measurements found in results/runs.csv")
    cpu_values = [float(row["cpu_mean_pct"]) for row in selected]
    mean_pct = sum(cpu_values) / len(cpu_values)
    hardware = json.loads(HARDWARE.read_text(encoding="utf-8"))
    logical_cpus = int(hardware["cpu_logical"])
    p1_writes = [
        row
        for row in rows
        if row["engine"] == "spark"
        and row["status"] == "OK"
        and row["stop_after"] == "write"
        and row["p"] == "1"
        and row["duration_s"].strip()
        and row["submit_duration_s"].strip()
    ]
    all_p1_core_minutes = {
        "without_startup": sum(float(row["p"]) * float(row["duration_s"]) for row in p1_writes) / 60,
        "with_startup": sum(float(row["p"]) * float(row["submit_duration_s"]) for row in p1_writes) / 60,
    }
    raw_ukdale_p1 = [
        row
        for row in p1_writes
        if row["dataset"] == "ukdale"
        and row["workload"] == "A"
        and row["scope"] == "raw"
    ]
    raw_ukdale_core_minutes = {
        "without_startup": sum(float(row["p"]) * float(row["duration_s"]) for row in raw_ukdale_p1) / 60,
        "with_startup": sum(float(row["p"]) * float(row["submit_duration_s"]) for row in raw_ukdale_p1) / 60,
    }
    result = {
        "source": "results/runs.csv cpu_mean_pct",
        "filter": "Spark, UK-DALE, workload A, raw scope, write completed, status OK, p=1",
        "runs": len(selected),
        "mean_system_cpu_percent": mean_pct,
        "logical_cpu_count": logical_cpus,
        "equivalent_logical_cores": mean_pct / 100 * logical_cpus,
        "interpretation": "System-wide CPU utilization sampled while Spark ran; not process-isolated Spark CPU.",
        "p1_core_minute_audit": {
            "formula": "sum(p * duration_seconds) / 60; submit_duration_seconds includes Spark startup",
            "all_spark_p1_write_runs": {
                "runs": len(p1_writes),
                **all_p1_core_minutes,
            },
            "ukdale_raw_workload_a_p1_write_runs": {
                "runs": len(raw_ukdale_p1),
                **raw_ukdale_core_minutes,
            },
            "report_claim": {"with_startup": 61.3, "without_startup": 39.9},
            "report_claim_reproduced_under_filters": False,
        },
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(
        f"mean system CPU at p=1: {mean_pct:.1f}% across {len(selected)} runs "
        f"(about {result['equivalent_logical_cores']:.2f} of {logical_cpus} logical CPUs)"
    )
    print(
        "p=1 core-minutes (all Spark writes): "
        f"{all_p1_core_minutes['with_startup']:.1f} with startup / "
        f"{all_p1_core_minutes['without_startup']:.1f} without"
    )
    print(f"saved {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

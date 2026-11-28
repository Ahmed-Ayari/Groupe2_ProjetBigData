# Project status

## Run 1 (archived)

The archived ledger contains 407 real campaign records dated 2026-11-25, all at code version `7f891df`. The table below is grouped directly from `results/archive_run1/runs.csv`.

| method | status | runs |
|---|---|---:|
| B0 | OK | 36 |
| B1 | OK | 24 |
| B2 | OK | 30 |
| B3 | OK | 25 |
| B4 | OK | 25 |
| B4_nomargin | OK | 30 |
| GRID | OK | 63 |
| GRID_AQEOFF | OK | 27 |
| GRID_Q | OK | 12 |
| GRID_STRAT | OK | 27 |
| PILOT | ERROR | 18 |
| PILOT | OK | 54 |
| SIZEUP | OK | 36 |

Status totals: ERROR=18, OK=389.

## Run 2 (current)

The current ledger contains 643 records at code version `5d4468a986`: 633 campaign records from 2026-11-28 and ten follow-up runs from 2026-11-29.

| method | status | runs |
|---|---|---:|
| B0 | OK | 39 |
| B0mp | OK | 48 |
| B1 | OK | 24 |
| B2 | OK | 45 |
| B3 | OK | 40 |
| B4 | OK | 40 |
| B4_nomargin | OK | 40 |
| GRID | OK | 126 |
| GRID_AQEOFF | OK | 54 |
| GRID_Q | OK | 24 |
| GRID_STRAT | OK | 54 |
| PILOT | OK | 63 |
| SIZEUP | EQUIV_FAIL | 1 |
| SIZEUP | OK | 45 |

Status totals: OK=642, EQUIV_FAIL=1. Run 1 remains archived under `results/archive_run1/`; code versions keep the ledgers distinct.

## Completed code and validation

- Vectorized MetroPT B0 window partials; retained the exact merge path and tested numeric equivalence and Spark equivalence.
- Spark MetroPT raw ingestion selects timestamp/sensor columns by name, including CSVs with a leading index column.
- Added UK-DALE multiprocessing B0mp to size-up and final campaign specifications; it merges compact per-file partials using the existing reducer.
- Fixed infeasible-decision miss counts, per-run hit-rate reporting, multiplicative margin, deadline scenarios, paired statistics, and second-lot calibration-grid coverage.
- Updated the incident mining evaluation and verified incident source rows against the UCI dataset page.
- Full pytest suite passed (44 tests, 2 PySpark/pandas version warnings); `make smoke` passed on synthetic data and wrote only to its isolated smoke results directory.
- Regenerated `docs/report_facts.md`, the held-out result tables, and figures from the Run 2 ledger.
- The log-linear held-out model accuracy is 12.4% MAPE (log-linear CV MAPE 11.2%, MAE 1.52 s). The selected fixed configuration is B2: p=4, P=64.
- Under moderate and tight deadlines, all 15 decisions per method hit the deadline for B2, B3, B4, and B4_nomargin. Under strict deadlines, B2 hits 86.7% and B3/B4/B4_nomargin hit 33.3%; B3 has one infeasible decision and B4 has one.
- Rechecked `SIZEUP` on `test_2` at p=2, P=64, Q=8 for repetitions 101-110: all ten runs passed equivalence (`p_mean` included; max scaled error 0). SHA-256 values of the five `test_2` FLAC files matched before and after. The original one-off `p_mean` mismatch was therefore not caused by changed inputs; it is consistent with a transient Spark result anomaly, but the saved failure report does not contain enough row-level evidence to establish its internal cause. Keep the original `EQUIV_FAIL` in the ledger.
- SHA-256 values are recorded for all 38 manifest-listed FLACs. The five files missing at the start of this follow-up were downloaded with the configured disk guard; their byte sizes matched the manifest.
- MetroPT expanding-window analysis evaluated 4 incidents; 3 were detected. This is ongoing-incident detection, never prediction; the first (18 Apr) incident has little training history.
- The optional larger-volume expansion was not retained: the week-12/13 download was too slow to complete within the available time. The verified original six-lot configuration is restored; its files remain disjoint between calibration and test.

## Remaining work

- Rebuild `dist/tests.zip` and `dist/results.zip` with `make package` after the final report review.
- Authors: write a state-of-the-art section with at least eight non-paywalled references published since 2023, complete the French/English abstract and author metadata, and fill `contributions.md`.
- The multi-node protocol is documented but has not been executed.

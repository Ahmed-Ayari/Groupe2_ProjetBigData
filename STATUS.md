# Project status

## Experiment records

The current campaign ledger is `results/runs.csv`: 643 records at code version
`5d4468a986`, comprising 642 `OK` records and one `EQUIV_FAIL`. It includes 633
campaign records from 2026-11-28 and ten follow-up `SIZEUP` runs from
2026-11-29. The separate Run 1 archive contains 407 records at code version
`7f891df` (389 `OK`, 18 `ERROR`) in `results/archive_run1/runs.csv`.

The selected fixed configuration remains B2 with p=4 and P=64. The calibration
log-linear model has 11.2% grouped-CV MAPE and 12.4% held-out MAPE. Under
moderate and tight deadlines, the tested B2/B3/B4 variants hit all 15
decisions; under strict deadlines, B2 hit 86.7% and B3/B4/B4_nomargin hit
33.3%. These results describe the tested lots and one local machine.

## Validation and data

The 45-test pytest suite passed, with two PySpark/pandas version warnings.
`make smoke` passed on synthetic data and wrote only to its isolated smoke
results directory. The one recorded `SIZEUP` equivalence failure on `test_2`
did not recur in ten follow-up runs; the original failure remains in the
ledger.

All 38 UK-DALE files listed by the manifests are present. Their SHA-256 values
are recorded, and the per-file manifests include decoded end times and
download status. Run 1 preparation timings are retained in
`results/archive_run1/preparation_costs.csv`.

## Scope and limitations

The experiments use Spark local mode on one machine; the documented multi-node
protocol was not executed. OS file-cache state was not controlled. MetroPT-3
results concern ongoing-incident detection, not failure prediction. A failed
equivalence record is retained rather than reclassified based on later runs.

The final report and presentation PDF were not present in the repository at
the time this status was written.

# TITLE: Joint optimisation of resources and partitioning for the analysis of real sensor data (MetroPT-3, UK-DALE)

Authors: TO_FILL | Supervisor: Dr. Chiraz Trabelsi | M2 DSIR, 2026-2027

## Résumé / Abstract
This study compares a local Python baseline and Spark configurations for UK-DALE batch processing, with
MetroPT-3 used for ongoing-incident analysis. A log-linear runtime model is calibrated on held-out-by-design
calibration data and used jointly with resource and partition choices. On Run 2, the model reached 11.2% grouped
CV MAPE and 12.4% held-out MAPE. Deadline hit rates are reported by scenario, without extrapolating beyond the
three test lots or claiming energy or CO2 savings. A French/English abstract and keywords remain to be completed.

## 1. Introduction
The project studies whether processing runtime can be controlled by jointly choosing Spark workers `p` and shuffle
partitions `P`, rather than tuning resources or partitions separately. Q1 measures the size-up crossover, Q2 measures
the effect of partitions and task-phase times, and Q3 evaluates deadline-aware cost decisions on held-out lots.
The experiment is restricted to one Linux PC with `local[p]`, three UK-DALE calibration lots, three test lots,
and one-house input. The primary evidence is the Run 2 ledger in `results/runs.csv` (643 campaign records).

## Part I
### 2. Foundations
Big data, partitioning, Amdahl, speedup S(p)=T(p0)/T(p), efficiency E=S/(p/p0), size-up, cost C=p x T (core-minutes), memory/network. TO_WRITE.

### 3. State of the art
Table (problem | technique/platform | data | method | calibration cost | metrics | limits).
Starting points: Flora (CCGrid 2025, https://eprints.gla.ac.uk/349741/); Resource Efficiency of Big Data Autoscaling (https://eprints.gla.ac.uk/346542/).
Other >= 6 non-paywalled references since 2023: TO_FIND (do not invent references).
Positioning: precise difference of this work. TO_WRITE.

## Part II
### 4. Contribution
The implementation separates acquisition, preparation, window processing, campaign execution, calibration, and
evaluation in `src/bigdata/`. B0 is a local chunked Python baseline, with optional multiprocessing for UK-DALE.
B1 uses Spark with the baseline single-worker setting; B2 freezes the lowest-cost fixed `(p,P)` choice selected on
calibration; B3 varies resources with the fixed partition choice; and B4 selects `(p,P)` jointly.
The selector minimizes predicted cost `p × T_hat` subject to `T_hat × (1 + relative margin) <= deadline`.
The Run 2 calibration uses 90 runs, and the fitted log-linear model is used in the final decisions.

### 5. Experimental study
5.1 Hardware and versions: environment/hardware.json. 5.2 Data and need: docs/audit_metropt3.md, manifests, licences (CC BY 4.0), quality, labels limits.
5.3 Protocol: lots, calibration/test split (manifests/splits.json), B0..B4, repetitions, caches, metrics, stopping criteria.
5.4 Results (each figure: title, axes with units, n trials, interpretation): see docs/report_facts.md and results/figures/*.md.
 - Q1 crossover: fig_time_vs_volume. Q2: fig_partitions_effect, fig_task_times, docs/pilot_diagnosis.md. Q3: fig_final_cost_hit_rate, fig_model_accuracy, results/final_*.csv.
 - Ablation B4 vs B3, failures table, equivalence table, calibration and preparation costs.
 - Data mining: results/metropt_mining.json (detection of an ongoing incident, not prediction).

Run 2 contains 643 campaign records at code version `5d4468a986`; 642 are `OK` and one `SIZEUP` run is
`EQUIV_FAIL`. Ten follow-up runs of the failing `test_2` SIZEUP configuration (repetitions 101-110) all passed
equivalence. The five input FLAC hashes matched before and after, so the original `p_mean` mismatch was not caused
by changed input files. This points to a non-reproducible, run-specific Spark result anomaly; the recorded summary
does not identify the lower-level cause, so the original failure remains recorded. The selected fixed configuration is B2 `(p=4,P=64)`. The log-linear selector
model has 11.23% grouped-CV MAPE and 1.52 s MAE, compared with 35.65% MAPE for the volume-rule model and 17.61%
for the depth-3 tree. The multiplicative relative margin is 20.11%.

On held-out lots, the chosen configurations reach 100% hit rate under moderate and tight deadlines for B2, B3,
B4, and B4_nomargin. Under strict deadlines, B2 reaches 86.7%; B3, B4, and B4_nomargin reach 33.3%. B3 and B4
each contain one infeasible strict-decision; strict aggregate results cover only two test lots. Per-lot and
paired-ratio estimates therefore remain the primary evidence, and no bootstrap interval is reported for aggregates
with fewer than five independent test lots.

MetroPT-3 expanding-window evaluation detects 3 of 4 incidents (75%), with a median detection delay of 10 minutes
and 0.519 false alerts per day outside incidents. These claims describe detection of ongoing incidents, not
failure prediction. The first incident has comparatively little preceding training history.

Validation includes 44 passing pytest tests and a completed synthetic `make smoke` run. The smoke pipeline was
isolated by `configs/smoke.yaml` and is not a replacement for the real Run 2 campaign.
5.5 Discussion: threats to validity (one machine, one house, OS cache, few lots), socio-economic utility (sourced), sobriety (core-minutes are not kWh/CO2).

### 6. Conclusion and perspectives
Answer to the research question, effective contributions, limits, doctoral perspectives (multi-node: docs/distributed_protocol.md, NOT EXECUTED).

## References and annexes
Datasets with DOI and licence; tools; code, manifest, full grid, raw measures, reproduction guide.

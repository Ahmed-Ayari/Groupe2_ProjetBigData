# Pilot diagnosis (generated from results/runs.csv, method=PILOT, UK-DALE, raw scope)

| lot | p | decode (s) | compute-decode (s) | write-compute (s) | total (s) | dominant phase |
|---|---|---|---|---|---|---|
| cal_1 | 1 | 10.06 | 0.80 | 0.55 | 11.42 | read+decode |
| cal_1 | 2 | 9.80 | 0.75 | 0.45 | 11.00 | read+decode |
| cal_1 | 4 | 7.72 | 0.62 | 0.49 | 8.83 | read+decode |

For the measured `cal_1` pilot, read and decode dominate total duration. Increasing `p` from 1 to 4 reduces
total median time from 11.42 s to 8.83 s, mainly by reducing decode time. This makes read partitioning `Q`
plausible as an additional tuning knob; it does not prove a benefit outside these runs or on a cluster.
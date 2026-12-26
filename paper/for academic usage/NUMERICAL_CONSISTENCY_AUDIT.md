# Numerical consistency audit

Source records were checked before the final build; no new LLM inference was run.

| Claim | Authoritative evidence | Manuscript status |
|---|---|---|
| Production trajectories | `runs/extension/analysis_v3/x04_x06_summary.json` | 3,072 |
| Valid/invalid J1 | same v3 summary and raw JSONL | 2,943 valid; 129 invalid |
| Valid J2 | same v3 summary | 3,072 |
| Fresh replication | `runs/extension/replication_v3/manifest.json` | 384 |
| Primary P3-P1 | `runs/extension/analysis_v3/primary_estimand.json` | -0.00379533 |
| Sensitivity interval | v3 statistics record | [-0.01621627, 0.00773933] |
| Fresh action agreement | v3 replication comparison | 0.47395833 |
| Mean absolute probability difference | v3 replication comparison | 0.17455140 |
| E07 unit | `runs/full/raw/E07.csv`, field `nanosec` | Figure 4 converted to milliseconds; raw unit disclosed |

The final PDF abstract, results, discussion, Table 3, Figure 7, and replication statements were text-audited against these checkpoints. Figure 1 had no editable source in the repository, so `scripts/correct_figure1_v3_labels.py` made only three targeted raster corrections in the Results & Audit panel. The original byte-identical backup and changed fields are recorded in `FIGURE1_V3_CORRECTION_RECORD.json`. The embedded film still's rights status remains unresolved and is not asserted as cleared.

# Final claim-to-evidence matrix

| Claim in abstract/main results | Authoritative evidence | Verification |
|---|---|---|
| Six bounded spacetime environments and eight deterministic experiments | `runs/full`, `runs/replay`, core protocol and E01--E08 records | `python -m when verify --run runs/full` and replay both PASS |
| 3,072 production, 576 deterministic baseline, and 384 fresh replication trajectories | `runs/extension/production_v3/`, `runs/extension/deterministic_baselines_v3/`, `runs/extension/fresh_replication_v3/` plus `CLAIM_EVIDENCE_LEDGER.csv` | `recompute_claims.py` PASS; denominators are stated in Table 4 |
| P3-P1 Brier difference `-0.00379533` | v3 processed statistics, `recompute_claims.py`, Table 4, Figure 1 | independent recomputation PASS |
| Case-composition sensitivity interval `[-0.01621627, 0.00773933]` from 10,000 resamples | v3 sensitivity artifact and Table 4 | independent recomputation PASS; interval is explicitly non-confirmatory |
| Fresh action agreement `0.47395833` and mean absolute probability difference `0.17455140` | fresh replication summary and Table 4 | independent recomputation PASS |
| Zero deterministic transition replay mismatches | `runs/replay` verifier and replay audit | verifier PASS |
| Indexed and flat Q1--Q4 equality | SQLite/flat audit plus `runs/extension/duckdb_parquet_v1/duckdb_parquet_benchmark.json` | 4/4 native DuckDB result sets match Python reference |
| Bounded data-management performance evidence | architecture/scalability v3 outputs and native DuckDB/Parquet audit | measured locally; no general speed advantage claimed |
| Historical source propositions are distinct from the 2026 packet/model run | Figure 10, source-to-packet table, `FIGURE_SOURCE_MAP.md` | visual and source-map audit |
| Cross-timeline causal interpretation is a provenance graph, not backward information flow | Figure 11 and causal graph records | visual inspection and protocol audit |
| Limitations: one local Qwen model, unstable fresh generation, no human participants, no physical time travel or canonical film events | Section 11 and `AUTHOR_CHECKLIST.md` | text audit; no broader claim is made |

# WHEN final completion audit

Date: 2026-12-26

## Computational gates

| Requirement | Evidence | Status |
|---|---|---|
| E01--E08 production matrix | `runs/full/raw/`, `runs/full/audit.json` | PASS |
| E01--E08 clean replay | `runs/replay/replay_compare.json`; `python -m when verify --run runs/replay` | PASS |
| E04e recovery | `runs/full/raw/E04e.csv` | PASS |
| Robust exact-C comparison | `runs/full/processed/E05_mcnemar.csv` | PASS; 0 float64/C discordances |
| Corrected J1 event definition | `runs/extension/analysis_v3/j1_event_definition_audit.json` | PASS |
| Corrected production inference | `runs/extension/production_v3/` | PASS; 3,072 rows |
| Independent fresh replication | `runs/extension/replication_v3/comparison.json` | PASS; 384 matched rows |
| Architecture ablation | `runs/extension/ablation_v1/architecture_ablation.json` | PASS |
| Scalability benchmark | `runs/extension/scalability_v2/scalability_benchmark.json` | PASS |
| Manuscript claim recomputation | `paper/ssdbm2027/recompute_claims.py` | PASS |
| PDF compilation and page limit | `paper/ssdbm2027/main.pdf` | PASS; 11 pages |
| Evidence archive integrity | `runs/WHEN_evidence_bundle_v12.zip`, `runs/ARCHIVE_SHA256.txt` | PASS |

## Author-controlled gates

- Confirm author spelling, affiliation, contributions, funding, conflicts, AI-use disclosure, and any email/ORCID details.
- Decide whether “What History can be ENgineer” is an approved expansion of WHEN.
- Complete independent mathematical, novelty, source-locator, and licensing review.
- Provide a reviewer-accessible archive or repository URL before submission.

These gates are intentionally not fabricated or marked computationally passed. No submission or remote publication has been performed.

# WHEN completion audit — 2026-12-26

This audit records the strongest current evidence and does not convert unresolved author or publication actions into PASS results.

| Requirement | Current evidence | Result |
|---|---|---|
| Authoritative LaTeX source revised | `main.tex`; 11-page ACM build in `final_build_scientifically_ready2/main.pdf` | PASS |
| Main J1 target, forced-KEEP label, Brier formula, exact P3-P1 cells/weights, invalid-row handling, denominators, and sensitivity interpretation | Section 6.1 and Table 4 of `main.tex`; `FINAL_CLAIM_EVIDENCE_MATRIX.md` | PASS |
| Corrected v3 values preserved | PDF/source and `recompute_claims.py` | PASS: `-0.00379533`, `[-0.01621627, 0.00773933]`, `0.47395833`, `0.17455140` |
| Data-management schema, Q1-Q4, provenance, validation, hypothetical walkthrough | Table 1 and Section 3 of `main.tex` | PASS |
| Native DuckDB/Parquet benchmark | `runs/extension/duckdb_parquet_v1/duckdb_parquet_benchmark.json`, raw timings and SQL | PASS: four sizes, Q1-Q4 matches Python reference |
| Core/replay/claim verification | `python -m when verify --run runs/full`; replay; `recompute_claims.py` | PASS |
| Figure 1 placement and correction provenance | 200-DPI render; `FIGURE1_CHECKSUM.txt`; `FIGURE1_V3_CORRECTION_RECORD.json`; original backup | PASS, with film-still rights unresolved |
| Figures and page layout | 11 rendered pages in `final_render_scientifically_ready2_200/`; montage and enlarged-page review | PASS; minor TeX box diagnostics are recorded, with no visible clipping |
| References and citation resolution | clean compiled bibliography; Einstein 1905 and Avengers screenplay present; `REFERENCES_AUDIT.md` | PASS for targeted audit; full external source/licence verification remains author action |
| Reproducible evidence package | `WHEN_SSDBM2027_SCIENTIFICALLY_READY_RELEASE_CANDIDATE_20261226_031700.zip` | PASS locally; archive is not publicly reviewer-accessible |
| Independent reproduction and integrity audit | core verifier, replay verifier, claim recomputation, DuckDB correctness checks | PASS locally |
| Reviewer-accessible repository/archive URL, version and license | `REPRODUCIBILITY_STATEMENT.md`, `AUTHOR_CHECKLIST.md` | BLOCKED: no public archive was authorized or published |
| Author spelling, declarations, rights, and final source-locator approval | `AUTHOR_CHECKLIST.md` | BLOCKED pending author confirmation |

## Current disposition

`WHEN_SSDBM2027_SCIENTIFICALLY_READY_FOR_AUTHOR_REVIEW`

The independent computational and layout work is complete locally. The objective's stronger submission-evidence state cannot be claimed until the authors provide the reviewer-accessible archive/repository decision and resolve the listed author, licensing, figure-rights, and source-verification gates. No manuscript submission or remote push was performed.

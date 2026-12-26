# WHEN SSDBM 2027 release candidate

This directory is a local, reproducible release candidate for author and reviewer preparation. It is not a public archive and has not been submitted to SSDBM. The manuscript is compiled from `main.tex` with Tectonic 0.17.0 in ACM `sigconf,review` mode; the current build has 11 letter-size pages including references.

## Reproduction

From the repository root:

```powershell
$env:PYTHONPATH='src'
python -m when verify --run runs/full
python -m when verify --run runs/replay
python paper/ssdbm2027/recompute_claims.py
python scripts/duckdb_parquet_benchmark.py
cd paper/ssdbm2027
..\..\tools\tectonic-0.17.0\tectonic.exe --keep-logs --keep-intermediates --outdir final_build_scientifically_ready2 main.tex
```

The DuckDB benchmark writes a fresh result under `runs/extension/duckdb_parquet_v1/`; its 30,000, 300,000, and 1,000,000 row panels are deterministic expansions, not new model observations. The 3,072-row production panel is the local Qwen v3 evidence.

## Included evidence

The package contains the authoritative LaTeX source and bibliography, compiled PDF, figures and correction record, E01--E08/core verification records, v3 production and replication summaries, native DuckDB/Parquet raw timings and SQL, claim/evidence ledgers, visual/layout/numerical audits, simulated peer-review record, and author checklist. The original Figure 1 raster is retained separately as a backup; the working raster has three documented v3 label repairs.

## Publication gates

Before submission, authors must provide a reviewer-accessible versioned archive or repository URL and license, confirm author spellings and affiliation, approve the WHEN expansion wording, verify source editions/locators and mathematical derivations, confirm funding/conflicts/contributions/AI-use declarations, and resolve redistribution rights for the embedded film still and other supplied assets. No email address, ORCID, funding, conflict, or public URL is invented here.

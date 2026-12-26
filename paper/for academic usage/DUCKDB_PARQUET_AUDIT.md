# Native DuckDB/Parquet supplementary audit

Status: `PASS` for the implemented bounded baseline; not a universal database ranking.

## Protocol

The benchmark uses `runs/extension/production_v3/trajectories.jsonl` (SHA256 `1cc79148996fffd207a8edb78d8638e70357a34b0b181a588df1a57b1484866a`) and the same Q1--Q4 semantics as the existing JSONL/SQLite/Parquet comparison:

- Q1: total row count;
- Q2: environment groups;
- Q3: packet/prompt-version groups;
- Q4: action groups.

Only the columns required by those queries are projected. The 3,072-row panel is the corrected v3 model-generated panel. The 30,000, 300,000, and 1,000,000 panels are deterministic cyclic expansions and are not new model observations.

DuckDB 1.5.6 was run through `scripts/duckdb_parquet_benchmark.py`. Five timing repeats were collected for each size. “Cold” means a fresh DuckDB connection for each query bundle; it does not evict the operating-system page cache. “Warm” reuses a connection after one warm-up bundle. Raw timings are in `runs/extension/duckdb_parquet_v1/raw_timings.csv`; SQL is in `duckdb_queries.sql`; the complete result is `duckdb_parquet_benchmark.json`.

## Results

| records | Parquet bytes | build/ingestion ms | cold median ms | warm median ms | Q1--Q4 equality |
|---:|---:|---:|---:|---:|---|
| 3,072 | 5,693 | 567.790 | 21.996 | 7.091 | PASS |
| 30,000 | 106,303 | 72.190 | 21.596 | 6.612 | PASS |
| 300,000 | 892,899 | 466.372 | 25.097 | 11.111 | PASS |
| 1,000,000 | 3,271,706 | 1,310.008 | 28.915 | 13.910 | PASS |

The native baseline is deliberately not pooled with the common Python-materialization timings. The latter measures a selected-column read followed by Python materialization; native DuckDB measures SQL aggregation over Parquet. The cold regime is connection-cold, not cache-cold. RSS deltas are process diagnostics, not a reliable peak-memory benchmark.

## Interpretation

The supplementary result removes the methodological ambiguity that the earlier Python-only Parquet measurement could be read as a general Parquet speed claim. It shows that native execution has a different performance profile, while all audited query answers remain identical. The evidence supports a bounded statement about these workloads and host only; it does not establish a general ranking among JSONL, SQLite, Parquet, or DuckDB.

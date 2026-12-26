# Scalability benchmark

Command:

```powershell
python scripts/scalability_benchmark.py
```

Output: `runs/extension/scalability_v2/scalability_benchmark.json`.

The 3,072-row input is the original model-generated panel. The 30,000-,
300,000-, and 1,000,000-row panels are deterministic cyclic expansions and are
marked `synthetic_expansion=true`. JSONL, SQLite, and Parquet use the same
Q1--Q4 count/group semantics. The benchmark records construction time, file
size, query median/IQR, and Python allocation peak. Results are local host
measurements; they do not establish a universal speed ranking.

"""Native DuckDB/Parquet baseline for the audited Q1--Q4 workloads.

This benchmark is deliberately separate from the existing Python-materialized
Parquet numbers.  It uses the corrected v3 production panel, deterministically
cyclically expands only for the three larger sizes, projects only the columns
needed by Q1--Q4, records build/ingestion and storage, and reports two timing
regimes:

* cold: a new DuckDB connection for each measured query bundle;
* warm: one connection reused for repeated query bundles after one warm-up.

The cold label means a fresh database connection, not a guaranteed OS page
cache eviction.  No claim about physical cold-cache performance is made.
"""
from __future__ import annotations

import csv
import json
import os
import statistics
import time
from pathlib import Path

import duckdb
import pyarrow as pa

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "runs/extension/production_v3/trajectories.jsonl"
OUT = ROOT / "runs/extension/duckdb_parquet_v1"
SIZES = (3072, 30000, 300000, 1000000)
REPEATS = 5

QSQL = {
    "Q1": "SELECT COUNT(*)::BIGINT AS n FROM read_parquet(?)",
    "Q2": "SELECT environment, COUNT(*)::BIGINT AS n FROM read_parquet(?) GROUP BY environment ORDER BY environment",
    "Q3": "SELECT packet, prompt_version, COUNT(*)::BIGINT AS n FROM read_parquet(?) GROUP BY packet, prompt_version ORDER BY packet, prompt_version",
    "Q4": "SELECT action, COUNT(*)::BIGINT AS n FROM read_parquet(?) GROUP BY action ORDER BY action",
}


def compact(row: dict, index: int, synthetic: bool) -> dict:
    sim = row["sim"]
    return {
        "trajectory_id": row["trajectory_id"] if not synthetic else f"synthetic-{index:07d}-{row['trajectory_id']}",
        "environment": row["environment"],
        "packet": row["packet"],
        "prompt_version": row["prompt_version"],
        "action": row["action"],
        "route": bool(row["route"]),
        "j1_valid": bool(row["j1_valid"]),
        "origin_vulnerability": int(sim["origin_vulnerability"]),
        "synthetic": bool(synthetic),
    }


def expected(rows: list[dict]) -> dict:
    q2: dict[str, int] = {}
    q3: dict[str, int] = {}
    q4: dict[str, int] = {}
    for row in rows:
        q2[row["environment"]] = q2.get(row["environment"], 0) + 1
        key = f"{row['packet']}/{row['prompt_version']}"
        q3[key] = q3.get(key, 0) + 1
        q4[row["action"]] = q4.get(row["action"], 0) + 1
    return {"Q1": len(rows), "Q2": q2, "Q3": q3, "Q4": q4}


def run_queries(con: duckdb.DuckDBPyConnection, path: Path) -> dict:
    p = str(path).replace("'", "''")
    q1 = int(con.execute(QSQL["Q1"], [p]).fetchone()[0])
    q2 = {str(k): int(v) for k, v in con.execute(QSQL["Q2"], [p]).fetchall()}
    q3 = {f"{a}/{b}": int(v) for a, b, v in con.execute(QSQL["Q3"], [p]).fetchall()}
    q4 = {str(k): int(v) for k, v in con.execute(QSQL["Q4"], [p]).fetchall()}
    return {"Q1": q1, "Q2": q2, "Q3": q3, "Q4": q4}


def rss_bytes() -> int | None:
    try:
        import psutil

        return int(psutil.Process(os.getpid()).memory_info().rss)
    except Exception:
        return None


def median_stats(values: list[float]) -> dict:
    return {
        "values_ms": values,
        "median_ms": statistics.median(values),
        "iqr_ms": max(values) - min(values),
        "repeats": len(values),
    }


def main() -> None:
    base = [json.loads(line) for line in SOURCE.read_text(encoding="utf-8").splitlines()]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "duckdb_queries.sql").write_text(
        "\n\n".join(f"-- {name}\n{sql}" for name, sql in QSQL.items()) + "\n",
        encoding="utf-8",
    )
    raw_timing_rows: list[dict] = []
    results = []

    for n in SIZES:
        synthetic = n != len(base)
        rows = [compact(base[i % len(base)], i, synthetic) for i in range(n)]
        out_dir = OUT / f"n_{n}"
        out_dir.mkdir(parents=True, exist_ok=True)
        parquet = out_dir / "records.parquet"
        source_json = out_dir / "source_manifest.json"
        source_json.write_text(
            json.dumps(
                {
                    "source": str(SOURCE.relative_to(ROOT)),
                    "source_sha256": __import__("hashlib").sha256(SOURCE.read_bytes()).hexdigest(),
                    "records": n,
                    "synthetic_expansion": synthetic,
                    "expansion": "cyclic deterministic expansion of corrected v3 rows" if synthetic else "original corrected v3 panel",
                },
                indent=2,
            ),
            encoding="utf-8",
        )

        build_start = time.perf_counter_ns()
        con = duckdb.connect()
        try:
            con.register("rows_view", pa.Table.from_pylist(rows))
            con.execute("CREATE TABLE records AS SELECT * FROM rows_view")
            con.execute("COPY records TO ? (FORMAT PARQUET, COMPRESSION ZSTD, OVERWRITE_OR_IGNORE TRUE)", [str(parquet)])
        finally:
            con.close()
        build_ms = (time.perf_counter_ns() - build_start) / 1e6

        exp = expected(rows)
        check = duckdb.connect()
        try:
            observed = run_queries(check, parquet)
        finally:
            check.close()
        if observed != exp:
            raise RuntimeError(f"correctness failure at n={n}: {observed} != {exp}")

        cold_values: list[float] = []
        cold_rss: list[int] = []
        for repeat in range(REPEATS):
            before = rss_bytes()
            start = time.perf_counter_ns()
            cold = duckdb.connect()
            try:
                run_queries(cold, parquet)
            finally:
                cold.close()
            elapsed = (time.perf_counter_ns() - start) / 1e6
            after = rss_bytes()
            cold_values.append(elapsed)
            if before is not None and after is not None:
                cold_rss.append(max(0, after - before))
            raw_timing_rows.append({"records": n, "regime": "cold_new_connection", "repeat": repeat + 1, "elapsed_ms": elapsed, "rss_delta_bytes": None if before is None or after is None else max(0, after - before)})

        warm = duckdb.connect()
        try:
            run_queries(warm, parquet)
            warm_values: list[float] = []
            warm_rss: list[int] = []
            for repeat in range(REPEATS):
                before = rss_bytes()
                start = time.perf_counter_ns()
                run_queries(warm, parquet)
                elapsed = (time.perf_counter_ns() - start) / 1e6
                after = rss_bytes()
                warm_values.append(elapsed)
                if before is not None and after is not None:
                    warm_rss.append(max(0, after - before))
                raw_timing_rows.append({"records": n, "regime": "warm_reused_connection", "repeat": repeat + 1, "elapsed_ms": elapsed, "rss_delta_bytes": None if before is None or after is None else max(0, after - before)})
        finally:
            warm.close()

        results.append(
            {
                "records": n,
                "synthetic_expansion": synthetic,
                "source_manifest": str(source_json.relative_to(ROOT)),
                "query_semantics": "Q1 total count; Q2 environment groups; Q3 packet/prompt groups; Q4 action groups",
                "correctness": {"matches_python_reference": True, "observed": observed},
                "parquet": {
                    "bytes": parquet.stat().st_size,
                    "build_ingestion_ms": build_ms,
                    "projected_columns": ["environment", "packet", "prompt_version", "action"],
                    "cold_new_connection": median_stats(cold_values) | {"rss_delta_bytes_max": max(cold_rss) if cold_rss else None},
                    "warm_reused_connection": median_stats(warm_values) | {"rss_delta_bytes_max": max(warm_rss) if warm_rss else None},
                },
                "notes": "Cold means a fresh DuckDB connection; OS cache eviction was not controlled. Larger panels are deterministic cyclic expansions, not new model generations." if synthetic else "Original corrected v3 production panel; cold means a fresh DuckDB connection and OS cache eviction was not controlled.",
            }
        )
        print(json.dumps({"records": n, "correct": True, "free_bytes": __import__("shutil").disk_usage(OUT).free}))

    (OUT / "raw_timings.csv").write_text("", encoding="utf-8")
    with (OUT / "raw_timings.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["records", "regime", "repeat", "elapsed_ms", "rss_delta_bytes"])
        writer.writeheader()
        writer.writerows(raw_timing_rows)
    result = {
        "status": "PASS",
        "duckdb_version": duckdb.__version__,
        "source": str(SOURCE.relative_to(ROOT)),
        "source_sha256": __import__("hashlib").sha256(SOURCE.read_bytes()).hexdigest(),
        "sizes": list(SIZES),
        "repeats": REPEATS,
        "results": results,
        "limitations": [
            "Cold timings use a fresh DuckDB connection but do not evict the operating-system page cache.",
            "Only the 3,072-row panel is model-generated; larger panels are deterministic cyclic expansions.",
            "RSS deltas are process-level diagnostics and are null when psutil is unavailable.",
            "The benchmark is one-host evidence, not a universal database ranking.",
        ],
    }
    (OUT / "duckdb_parquet_benchmark.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps({"status": "PASS", "duckdb_version": duckdb.__version__, "sizes": list(SIZES)}, indent=2))


if __name__ == "__main__":
    main()

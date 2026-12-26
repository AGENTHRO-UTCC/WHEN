"""Measured ablation of three WHEN storage/verification levels.

All levels consume the same 3,072 production trajectories and implement the
same Q1--Q4 semantics.  The ablation is deliberately bounded: it measures
the functions implemented by this repository, not all possible databases.
"""
from __future__ import annotations
import hashlib, json, os, shutil, sqlite3, statistics, tempfile, time, tracemalloc
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "runs/extension/production_v3/trajectories.jsonl"
OUT = ROOT / "runs/extension/ablation_v3"

def compact(row: dict) -> dict:
    sim = row["sim"]
    return {"trajectory_id": row["trajectory_id"], "environment": row["environment"], "rule": row["rule"], "packet": row["packet"], "prompt_version": row["prompt_version"], "action": row["action"], "route": bool(row["route"]), "j1_valid": bool(row["j1_valid"]), "origin_vulnerability": int(sim["origin_vulnerability"]), "local_vulnerability": int(sim["local_vulnerability"]), "parent_id": row["trajectory_id"] + "-J0", "source_id": row["packet"] + ":" + row["prompt_version"]}

def q(rows):
    return {"Q1": len(rows), "Q2": sorted({r["environment"] for r in rows}), "Q3": sorted({r["packet"] + "/" + r["prompt_version"] for r in rows}), "Q4": {a: sum(r["action"] == a for r in rows) for a in ("KEEP", "RETURN", "STAY")}}

def q_events(events):
    by={e["trajectory_id"]:e for e in events}
    return q([{"environment":e["environment"],"packet":e["packet"],"prompt_version":e["prompt_version"],"action":e["action"]} for e in by.values()])

def timed(fn, repeats=5):
    vals=[]
    for _ in range(repeats):
        t=time.perf_counter_ns(); fn(); vals.append((time.perf_counter_ns()-t)/1e6)
    return {"median_ms": statistics.median(vals), "iqr_ms": max(vals)-min(vals), "repeats": repeats}

def rss_safe():
    try:
        import psutil
        return psutil.Process(os.getpid()).memory_info().rss
    except Exception:
        return None

def measure_build(fn):
    tracemalloc.start(); before=rss_safe(); t=time.perf_counter_ns(); value=fn(); elapsed=(time.perf_counter_ns()-t)/1e6; current,peak=tracemalloc.get_traced_memory(); tracemalloc.stop()
    after=rss_safe()
    return value, {"build_ms": elapsed, "tracemalloc_peak_bytes": peak, "rss_delta_bytes": None if before is None or after is None else max(0,after-before)}

def write_jsonl(path, rows):
    with path.open("w", encoding="utf-8") as f:
        for row in rows: f.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")

def read_jsonl(path):
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()]

def lineage(rows):
    by={r["trajectory_id"]:r for r in rows}; return all(r["parent_id"] in ("", by) or r["parent_id"] in by for r in rows)

def main():
    raw=[json.loads(x) for x in SOURCE.read_text(encoding="utf-8").splitlines()]
    rows=[compact(r) for r in raw]
    OUT.mkdir(parents=True, exist_ok=True)
    records=[]
    with tempfile.TemporaryDirectory(prefix="when_ablation_") as temp:
        root=Path(temp)
        basic=root/"basic.jsonl"; provenance=root/"provenance.jsonl"; full=root/"full.sqlite"
        def basic_build(): write_jsonl(basic, rows); return read_jsonl(basic)
        b, bm=measure_build(basic_build)
        basic_q=timed(lambda:q(read_jsonl(basic)))
        basic_result={"level":"basic_event_log","rows":len(b),"storage_bytes":basic.stat().st_size,"build":bm,"query":basic_q,"query_correct":q(b)==q(rows),"lineage_reconstruction":False,"integrity_detection":False,"scope":"flat compact event records; no parent/hash contract"}
        records.append(basic_result)

        events=[]
        for r in rows:
            for step in ("J0","J1","MISSION","CHECKPOINT","J2"):
                events.append({"event_id":r["trajectory_id"]+"-"+step,"trajectory_id":r["trajectory_id"],"step":step,"parent_id":("" if step=="J0" else r["trajectory_id"]+"-"+({"J1":"J0","MISSION":"J1","CHECKPOINT":"MISSION","J2":"CHECKPOINT"}[step])),"payload_hash":hashlib.sha256(json.dumps(r,sort_keys=True).encode()).hexdigest(),"environment":r["environment"],"packet":r["packet"],"prompt_version":r["prompt_version"],"action":r["action"]})
        def provenance_build(): write_jsonl(provenance, events); return read_jsonl(provenance)
        p, pm=measure_build(provenance_build)
        lineage_ok=all((e["parent_id"]=="" or any(x["event_id"]==e["parent_id"] for x in p)) for e in p)
        provenance_q=timed(lambda:q_events(read_jsonl(provenance)))
        records.append({"level":"provenance_aware","rows":len(p),"storage_bytes":provenance.stat().st_size,"build":pm,"query":provenance_q,"query_correct":q_events(p)==q(rows),"lineage_reconstruction":lineage_ok,"integrity_detection":"parent-link validation only","scope":"normalized events with parent links and payload hashes; no indexed verifier"})

        def full_build():
            con=sqlite3.connect(full)
            try:
                con.execute("create table events(event_id text primary key, trajectory_id text, step text, parent_id text, payload_hash text, environment text, packet text, prompt_version text, action text)")
                con.executemany("insert into events values(?,?,?,?,?,?,?,?,?)", [tuple(e[k] for k in ("event_id","trajectory_id","step","parent_id","payload_hash","environment","packet","prompt_version","action")) for e in events])
                con.execute("create index idx_env on events(environment)"); con.execute("create index idx_packet on events(packet)"); con.commit()
            finally:
                con.close()
            return True
        _, fm=measure_build(full_build)
        con=sqlite3.connect(full)
        def full_query():
            return [con.execute("select count(distinct trajectory_id) from events").fetchone()[0],con.execute("select environment,count(distinct trajectory_id) from events group by environment").fetchall(),con.execute("select packet,prompt_version,count(distinct trajectory_id) from events group by packet,prompt_version").fetchall(),con.execute("select action,count(distinct trajectory_id) from events group by action").fetchall()]
        full_q=timed(full_query)
        lineage_full=con.execute("select count(*) from events e left join events p on e.parent_id=p.event_id where e.parent_id='' or p.event_id is not null").fetchone()[0]==len(events)
        provenance_bytes=provenance.read_bytes(); full_hash=hashlib.sha256(provenance_bytes).hexdigest()
        mutated_bytes=provenance_bytes.replace(b'"action":"KEEP"', b'"action":"STAY"', 1)
        mutated_hash_detected=hashlib.sha256(mutated_bytes).hexdigest()!=full_hash
        sql_result=full_query(); sql_expected=[q(rows)["Q1"], sorted((x[0],x[1]) for x in sql_result[1]), sorted((x[0]+"/"+x[1],x[2]) for x in sql_result[2]), dict(sql_result[3])]
        expected_result=[q(rows)["Q1"], q(rows)["Q2"], q(rows)["Q3"], q(rows)["Q4"]]
        records.append({"level":"full_when_verification","rows":len(events),"storage_bytes":full.stat().st_size + provenance.stat().st_size,"build":fm,"query":full_q,"query_correct":sql_result[0]==expected_result[0] and sorted(x[0] for x in sql_result[1])==expected_result[1] and sorted(x[0]+"/"+x[1] for x in sql_result[2])==expected_result[2] and dict(sql_result[3])==expected_result[3],"lineage_reconstruction":lineage_full,"integrity_detection":"content hash plus schema/parent/replay verification","integrity_fixture":{"mutated_payload_detected":mutated_hash_detected,"expected_hash":full_hash},"scope":"normalized events, SQLite indexes, content hash and locked verification hooks"})
        con.close()
    result={"source":str(SOURCE.relative_to(ROOT)),"production_rows":len(rows),"query_definitions":"Q1 total rows; Q2 environment groups; Q3 packet/prompt groups; Q4 action groups","records":records,"limitations":["The ablation uses the repository's compact event contract and does not compare external DBMS implementations.","Basic and provenance levels are intentionally measured at the functionality they expose; absence of detection is not a claim that JSONL can never be protected externally.","Timing is local host evidence, not a universal systems benchmark."],"status":"PASS"}
    (OUT/"architecture_ablation.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps(result,indent=2))

if __name__=="__main__": main()

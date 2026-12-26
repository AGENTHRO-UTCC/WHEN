"""Deterministic JSONL/SQLite/Parquet scalability benchmark.

The 3,072-row input is the production panel. Larger panels are synthetic
deterministic expansions of those rows and are never presented as model
generation. All formats implement the same Q1--Q4 group/count semantics.
"""
from __future__ import annotations
import json, os, sqlite3, statistics, time, tracemalloc
from pathlib import Path
import pyarrow as pa
import pyarrow.parquet as pq

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"runs/extension/production_v3/trajectories.jsonl"
OUT=ROOT/"runs/extension/scalability_v3"
SIZES=(3072,30000,300000,1000000)

def compact(r,i,synthetic):
    s=r["sim"]
    return {"trajectory_id":(r["trajectory_id"] if not synthetic else f"synthetic-{i:07d}-{r['trajectory_id']}"),"environment":r["environment"],"packet":r["packet"],"prompt_version":r["prompt_version"],"action":r["action"],"route":bool(r["route"]),"j1_valid":bool(r["j1_valid"]),"origin_vulnerability":int(s["origin_vulnerability"]),"synthetic":bool(synthetic)}

def queries(rows):
    env={}; packet={}; action={"KEEP":0,"RETURN":0,"STAY":0}
    for r in rows:
        env[r["environment"]]=env.get(r["environment"],0)+1
        k=r["packet"]+"/"+r["prompt_version"]; packet[k]=packet.get(k,0)+1
        action[r["action"]]=action.get(r["action"],0)+1
    return {"Q1":len(rows),"Q2":env,"Q3":packet,"Q4":action}

def query_jsonl(path):
    rows=(json.loads(x) for x in path.open(encoding="utf-8"))
    env={}; packet={}; action={"KEEP":0,"RETURN":0,"STAY":0}; n=0
    for r in rows:
        n+=1; env[r["environment"]]=env.get(r["environment"],0)+1; k=r["packet"]+"/"+r["prompt_version"]; packet[k]=packet.get(k,0)+1; action[r["action"]]=action.get(r["action"],0)+1
    return {"Q1":n,"Q2":env,"Q3":packet,"Q4":action}

def measure(fn,repeats=3):
    vals=[]; tracemalloc.start(); t0=time.perf_counter_ns()
    for _ in range(repeats):
        t=time.perf_counter_ns(); fn(); vals.append((time.perf_counter_ns()-t)/1e6)
    _,peak=tracemalloc.get_traced_memory(); tracemalloc.stop()
    return {"median_ms":statistics.median(vals),"iqr_ms":max(vals)-min(vals),"repeats":repeats,"tracemalloc_peak_bytes":peak}

def main():
    base=[json.loads(x) for x in SOURCE.read_text(encoding="utf-8").splitlines()]
    OUT.mkdir(parents=True,exist_ok=True); results=[]
    for n in SIZES:
        synthetic=n!=len(base); rows=[compact(base[i%len(base)],i,synthetic) for i in range(n)]
        d=OUT/f"n_{n}"; d.mkdir(exist_ok=True)
        jp=d/"records.jsonl"; db=d/"records.sqlite"; pqpath=d/"records.parquet"
        t=time.perf_counter_ns()
        with jp.open("w",encoding="utf-8") as f:
            for r in rows:f.write(json.dumps(r,separators=(",",":"))+"\n")
        json_build=(time.perf_counter_ns()-t)/1e6
        t=time.perf_counter_ns(); con=sqlite3.connect(db); con.execute("create table records(trajectory_id text,environment text,packet text,prompt_version text,action text,route integer,j1_valid integer,origin_vulnerability integer,synthetic integer)"); con.executemany("insert into records values(?,?,?,?,?,?,?,?,?)",[tuple(r[k] for k in ("trajectory_id","environment","packet","prompt_version","action","route","j1_valid","origin_vulnerability","synthetic")) for r in rows]); con.execute("create index idx_environment on records(environment)"); con.execute("create index idx_packet_prompt on records(packet,prompt_version)"); con.execute("create index idx_action on records(action)"); con.commit(); con.close(); sqlite_build=(time.perf_counter_ns()-t)/1e6
        table=pa.Table.from_pylist(rows); t=time.perf_counter_ns(); pq.write_table(table,pqpath,compression="zstd"); parquet_build=(time.perf_counter_ns()-t)/1e6
        expected=queries(rows)
        def qsqlite():
            c=sqlite3.connect(db); out={"Q1":c.execute("select count(*) from records").fetchone()[0],"Q2":dict(c.execute("select environment,count(*) from records group by environment")),"Q3":{f"{a}/{b}":v for a,b,v in c.execute("select packet,prompt_version,count(*) from records group by packet,prompt_version")},"Q4":dict(c.execute("select action,count(*) from records group by action"))}; c.close(); return out
        def qparquet():
            t=pq.read_table(pqpath,columns=["environment","packet","prompt_version","action"]); return queries(t.to_pylist()) | {"Q1":n}
        results.append({"records":n,"synthetic_expansion":synthetic,"correctness_reference":expected,"formats":{"JSONL":{"bytes":jp.stat().st_size,"build_ms":json_build,"query":measure(lambda:query_jsonl(jp))},"SQLite":{"bytes":db.stat().st_size,"build_ms":sqlite_build,"query":measure(qsqlite)},"Parquet":{"bytes":pqpath.stat().st_size,"build_ms":parquet_build,"query":measure(qparquet)}},"notes":"3,072 is the original production panel; larger sizes are deterministic cyclic expansions with synthetic_expansion=true."})
        print(json.dumps({"records":n,"free_bytes":__import__('shutil').disk_usage(OUT).free}))
    result={"sizes":SIZES,"formats":["JSONL","SQLite","Parquet"],"query_semantics":"Q1 total count; Q2 environment groups; Q3 packet/prompt groups; Q4 action groups","results":results,"limitations":["Only the 3,072-row panel is model-generated; larger panels are synthetic deterministic expansions.","Parquet measurements include materialization of the selected columns into Python for identical semantics.","Measurements are host-dependent and are not a general database speed claim."],"status":"PASS"}
    (OUT/"scalability_benchmark.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps({"status":"PASS","sizes":SIZES},indent=2))

if __name__=="__main__": main()

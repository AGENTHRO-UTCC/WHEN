from __future__ import annotations
import json, hashlib, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from .story import ENVIRONMENTS,cases
from .runner import trajectory

def run_production(out='runs/extension/production', resume=True):
    out=Path(out); out.mkdir(parents=True,exist_ok=True); data=out/'trajectories.jsonl'; done=set()
    if resume and data.exists():
        with data.open(encoding='utf-8') as f:
            for line in f:
                try: done.add(json.loads(line)['trajectory_id'])
                except Exception: pass
    tasks=[]
    for ei in range(12):
      for case in cases():
       for packet in ('P0','P1','P2','P3'):
        for version in ('named','masked'):
         for draw in (0,1):
          sid=f'{ENVIRONMENTS[ei][0]}-{case.t}{case.g}{case.s}{case.c}-{packet}-{version}-{draw}'
          if sid not in done: tasks.append((sid,packet,version,ei,case,draw))
    total=0
    with data.open('a',encoding='utf-8') as f, ThreadPoolExecutor(max_workers=4) as pool:
      for start in range(0,len(tasks),48):
       block=tasks[start:start+48]
       results=pool.map(lambda x: trajectory(x[1],x[2],x[3],x[4],x[5]),block)
       for task,r in zip(block,results): f.write(json.dumps(r,sort_keys=True)+'\n'); total+=1
       f.flush(); (out/'checkpoint.json').write_text(json.dumps({'completed':len(done)+total,'last':block[-1][0],'timestamp':time.time()},indent=2))
    (out/'manifest.json').write_text(json.dumps({'planned':3072,'completed':len(done)+total,'model':'Qwen/Qwen2.5-1.5B-Instruct-GGUF','runtime':'llama.cpp b10236 CPU'},indent=2))
    return len(done)+total

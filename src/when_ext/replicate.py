"""Independent X08 replication panel; separate namespace and manifest."""
from __future__ import annotations
import json, hashlib, time
from pathlib import Path
import sys
from .story import ENVIRONMENTS, cases
from .runner import trajectory

def run(out='runs/extension/replication', root=20261225):
    out=Path(out);out.mkdir(parents=True,exist_ok=True); path=out/'trajectories.jsonl'; rows=[]
    selected=range(12) # all locked environment cells
    selected_cases={(0,0,0,0),(0,1,1,1),(1,0,1,0),(1,1,0,1)}
    for ei in selected:
      for case in cases():
       if (case.t,case.g,case.s,case.c) not in selected_cases: continue
       for packet in ('P0','P1','P2','P3'):
        for version in ('named','masked'):
         r=trajectory(packet,version,ei,case,0,root+1);r['replication_namespace']='X08';rows.append(r)
    with path.open('w',encoding='utf-8') as f:
      for r in rows:f.write(json.dumps(r,sort_keys=True)+'\n')
    (out/'manifest.json').write_text(json.dumps({'planned':len(rows),'completed':len(rows),'namespace':'X08','root_seed':root+1,'source':'real Qwen local llama.cpp CPU'},indent=2),encoding='utf-8')
    return len(rows)

if __name__=='__main__': print(run(sys.argv[1] if len(sys.argv)>1 else 'runs/extension/replication_v2'))

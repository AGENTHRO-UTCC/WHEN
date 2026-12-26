from pathlib import Path
import json,sys
from when_ext.story import ENVIRONMENTS,Case
from when_ext.runner import trajectory
out=Path(sys.argv[1] if len(sys.argv)>1 else 'runs/extension/pilot_v2');out.mkdir(parents=True,exist_ok=True)
rows=[]
for ei in range(12):
 for case in (Case(0,0,0,0),Case(1,1,1,1)):
  for version in ('named','masked'):
   r=trajectory('P0',version,ei,case,0,root=20261224);r['namespace']='X04_PILOT_V2';rows.append(r)
with (out/'trajectories.jsonl').open('w',encoding='utf-8') as f:
 for r in rows:f.write(json.dumps(r,sort_keys=True)+'\n')
(out/'pilot_report.json').write_text(json.dumps({'n':len(rows),'responses':len(rows)*2,'valid_j1':sum(x['j1_valid'] for x in rows),'valid_j2':sum(x['j2_valid'] for x in rows),'excluded_from_production_analysis':True},indent=2),encoding='utf-8')
print(len(rows))

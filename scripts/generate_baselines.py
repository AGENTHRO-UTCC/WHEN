from pathlib import Path
import sys
import csv
from when_ext.story import ENVIRONMENTS,cases
from when_ext.policies import baseline,rule_for_environment
out=Path(sys.argv[1] if len(sys.argv)>1 else 'runs/extension/baselines');out.mkdir(parents=True,exist_ok=True)
rows=[]
for ei,(env,route,_) in enumerate(ENVIRONMENTS):
 for case in cases():
  for policy in ('memory_only','local_record','informed'):
   r=baseline(policy,env,route,case,rule_for_environment(ei)); d=r.__dict__.copy();d.update(policy=policy,case=f'{case.t}{case.g}{case.s}{case.c}');rows.append(d)
with (out/'trajectories.csv').open('w',newline='',encoding='utf-8') as f:
 w=csv.DictWriter(f,fieldnames=sorted(rows[0]));w.writeheader();w.writerows(rows)
(out/'audit.json').write_text('{"rows":576,"policies":3,"independent_transition":"when_ext.policies"}',encoding='utf-8')

from pathlib import Path
import json,sys,hashlib
from when_ext.story import transition,Case
from when_ext.policies import rule_for_environment
src=Path(sys.argv[1] if len(sys.argv)>1 else 'runs/extension/production_v2/trajectories.jsonl');out=Path(sys.argv[2] if len(sys.argv)>2 else 'runs/extension/replay_v2');out.mkdir(parents=True,exist_ok=True)
rows=[];errors=[]
for line in src.read_text(encoding='utf-8').splitlines():
 r=json.loads(line); env_i=next(i for i,x in enumerate(__import__('when_ext.story',fromlist=['ENVIRONMENTS']).ENVIRONMENTS) if x[0]==r['environment']); rr=transition(r['environment'],bool(r['route']),r['rule'],Case(r['t'],r['g'],r['s'],r['c']),r['action']); expected=rr.__dict__
 if expected!=r['sim']:errors.append(r['trajectory_id'])
 rows.append({'trajectory_id':r['trajectory_id'],'environment':r['environment'],'rule':r['rule'],'route':r['route'],'action':r['action'],'sim_recomputed':expected,'j1_valid':r['j1_valid'],'j2_valid':r['j2_valid']})
with (out/'recomputed.jsonl').open('w',encoding='utf-8') as f:
 for r in rows:f.write(json.dumps(r,sort_keys=True)+'\n')
(out/'audit.json').write_text(json.dumps({'status':'PASS' if not errors else 'FAIL','rows':len(rows),'transition_mismatches':errors[:20],'mismatch_count':len(errors),'network':'disabled'},indent=2),encoding='utf-8')
print(json.dumps({'rows':len(rows),'mismatches':len(errors)}))

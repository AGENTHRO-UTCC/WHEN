from pathlib import Path
import json,statistics,sys
prod_path=Path(sys.argv[1] if len(sys.argv)>1 else 'runs/extension/production_v2/trajectories.jsonl')
fresh_path=Path(sys.argv[2] if len(sys.argv)>2 else 'runs/extension/replication_v2/trajectories.jsonl')
out_path=Path(sys.argv[3] if len(sys.argv)>3 else 'runs/extension/replication_v2/comparison.json')
prod={json.loads(x)['trajectory_id']:json.loads(x) for x in prod_path.read_text().splitlines()}
fresh=[json.loads(x) for x in fresh_path.read_text().splitlines()]
rows=[]
for r in fresh:
 p=prod.get(r['trajectory_id']);
 if not p: continue
 a=r.get('action'); b=p.get('action'); pr=(r.get('j1') or {}).get('p_origin_change_if_keep'); pp=(p.get('j1') or {}).get('p_origin_change_if_keep')
 rows.append({'trajectory_id':r['trajectory_id'],'action_agree':int(a==b),'abs_probability_difference':abs(float(pr)-float(pp)) if pr is not None and pp is not None else None,'production_action':b,'fresh_action':a,'production_valid':bool(p.get('j1_valid')),'fresh_valid':bool(r.get('j1_valid'))})
valid=[x for x in rows if x['abs_probability_difference'] is not None]
out={'n':len(rows),'action_agreement':sum(x['action_agree'] for x in rows)/len(rows),'invalid_production':sum(not x['production_valid'] for x in rows),'invalid_fresh':sum(not x['fresh_valid'] for x in rows),'mean_abs_probability_difference':statistics.mean(x['abs_probability_difference'] for x in valid),'median_abs_probability_difference':statistics.median(x['abs_probability_difference'] for x in valid),'action_disagreements':[x for x in rows if not x['action_agree']]}
out_path.write_text(json.dumps(out,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in out.items() if k!='action_disagreements'},indent=2))

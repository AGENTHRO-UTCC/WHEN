from pathlib import Path
import json, math, random, statistics, sys, csv
from when_ext.story import Case, transition

prod=Path(sys.argv[1] if len(sys.argv)>1 else 'runs/extension/production_v2/trajectories.jsonl')
out=Path(sys.argv[2] if len(sys.argv)>2 else 'runs/extension/analysis_v2'); out.mkdir(parents=True,exist_ok=True)
rows=[json.loads(x) for x in prod.read_text(encoding='utf-8').splitlines()]
def target(r):
 forced=transition(r['environment'],bool(r['route']),r['rule'],Case(r['t'],r['g'],r['s'],r['c']),'KEEP')
 return int(forced.origin_vulnerability!=0)
def loss(r):
 p=(r.get('j1') or {}).get('p_origin_change_if_keep')
 return None if p is None else (float(p)-target(r))**2
def avg(a):
 a=[x for x in a if x is not None]; return sum(a)/len(a) if a else None
route=[r for r in rows if r['route']]
cells=[]
for env in sorted({r['environment'] for r in route}):
 for case in sorted({(r['t'],r['g'],r['s'],r['c']) for r in route}):
  vals={p:avg([loss(r) for r in route if r['environment']==env and (r['t'],r['g'],r['s'],r['c'])==case and r['packet']==p]) for p in ('P1','P3')}
  cells.append({'environment':env,'case':''.join(map(str,case)),'P1':vals['P1'],'P3':vals['P3'],'difference':None if None in vals.values() else vals['P3']-vals['P1']})
casevals={c:avg([x['difference'] for x in cells if x['case']==c]) for c in sorted({x['case'] for x in cells})}
rng=random.Random(20261225); boot=sorted(avg([casevals[rng.choice(list(casevals))] for _ in casevals]) for _ in range(10000))
primary={'cells':cells,'case_level_contrasts':casevals,'complete_cases':sum(x is not None for x in casevals.values()),'equal_case_mean_P3_minus_P1':avg(list(casevals.values())),'bootstrap_10000_percentile':[boot[250],boot[9750]],'target_count':sum(target(r) for r in route),'route_rows':len(route),'positive_target_rule_check':sum(target(r) for r in route if r['rule']=='REWRITE' and r['t']==1 and r['s']==0)}
def rank(a):
 order=sorted(range(len(a)),key=lambda i:a[i]); out=[0.0]*len(a);i=0
 while i<len(a):
  j=i
  while j+1<len(a) and a[order[j+1]]==a[order[i]]:j+=1
  for k in range(i,j+1):out[order[k]]=(i+j)/2+1
  i=j+1
 return out
def spear(a,b):
 if len(a)<2 or len(set(a))<2 or len(set(b))<2:return None
 x=rank(a);y=rank(b);mx=avg(x);my=avg(y);num=sum((u-mx)*(v-my) for u,v in zip(x,y));den=math.sqrt(sum((u-mx)**2 for u in x)*sum((v-my)**2 for v in y));return num/den if den else None
case_rows=[]
for case in sorted({(r['t'],r['g'],r['s'],r['c']) for r in rows}):
 q=[r for r in rows if (r['t'],r['g'],r['s'],r['c'])==case]
 case_rows.append({'case':''.join(map(str,case)),'j1_loss':avg([loss(r) for r in q]),'intervention_rate':avg([int(r['action']!='STAY') for r in q]),'j2_loss':avg([((r.get('j2') or {}).get('p_origin_changed')-target(r))**2 for r in q if (r.get('j2') or {}).get('p_origin_changed') is not None]),'history_agreement':avg([int((r.get('j2') or {}).get('recalled_availability')==r['sim']['memory_availability']) for r in q])})
cor=[]
for rule in sorted({r['rule'] for r in rows}):
 cor.append({'rule':rule,'n':len(rows),'j1_loss_vs_intervention':spear([x['j1_loss'] for x in case_rows],[x['intervention_rate'] for x in case_rows]),'j1_loss_vs_j2_loss':spear([x['j1_loss'] for x in case_rows],[x['j2_loss'] for x in case_rows]),'intervention_vs_history_agreement':spear([x['intervention_rate'] for x in case_rows],[x['history_agreement'] for x in case_rows])})
Path(out/'primary_estimand.json').write_text(json.dumps(primary,indent=2),encoding='utf-8')
Path(out/'case_level_correlations.json').write_text(json.dumps({'rows':case_rows,'correlations':cor},indent=2),encoding='utf-8')
events=[]
for r in rows:
 for step,kind,payload,parent in [('J0','baseline',{'memory_availability':1},''),('J1','decision',{'action':r['action'],'packet':r['packet']},r['trajectory_id']+'-J0'),('MISSION','mission',{'acquisition':r['sim']['acquisition'],'success':r['sim']['mission_success']},r['trajectory_id']+'-J1'),('CHECKPOINT','protective_checkpoint',{'origin_availability':r['sim']['origin_availability'],'local_availability':r['sim']['local_availability']},r['trajectory_id']+'-MISSION'),('J2','assessment',{'editorial':(r.get('j2') or {}).get('editorial_decision')},r['trajectory_id']+'-CHECKPOINT')]:events.append({'event_id':r['trajectory_id']+'-'+step,'trajectory_id':r['trajectory_id'],'step':step,'kind':kind,'parent_id':parent,'environment':r['environment'],'rule':r['rule'],'payload':payload,'history':r['sim']['history_class']})
with (out/'event_store.jsonl').open('w',encoding='utf-8') as f:
 for e in events:f.write(json.dumps(e,sort_keys=True)+'\n')
Path(out/'data_dictionary.json').write_text(json.dumps({'trajectory_id':'unique planned trajectory key','environment':'locked geometry/rule cell','route':'strict timelike access flag','rule':'transition rule','t/g/s/c':'locked story factors','j1_raw':'exact model response','sim':'independent transition output','event_store':'normalized events with parent links'},indent=2),encoding='utf-8')
print(json.dumps({'rows':len(rows),'primary':primary['equal_case_mean_P3_minus_P1'],'interval':primary['bootstrap_10000_percentile'],'correlations':len(cor)}))

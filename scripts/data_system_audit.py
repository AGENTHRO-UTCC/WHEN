from pathlib import Path
import json,sqlite3,time,statistics,sys
from collections import Counter
base=Path(sys.argv[1] if len(sys.argv)>1 else 'runs/extension/production_v2'); outdir=Path(sys.argv[2] if len(sys.argv)>2 else 'runs/extension/analysis_v2')
rows=[json.loads(x) for x in (base/'trajectories.jsonl').read_text().splitlines()]
db=sqlite3.connect(outdir/'trajectory_index.sqlite')
def indexed(sql,args=()): return [tuple(x) for x in db.execute(sql,args)]
flat1=len(rows);idx1=indexed('select count(*) from trajectories')[0][0]
flat2=Counter(x['environment'] for x in rows);idx2=dict(indexed('select environment,count(*) from trajectories group by environment'))
flat3=Counter((x['packet'],x['prompt_version']) for x in rows);idx3={(a,b):c for a,b,c in indexed('select packet,prompt_version,count(*) from trajectories group by packet,prompt_version')}
flat4=Counter(x['action'] for x in rows);idx4=dict(indexed('select action,count(*) from trajectories group by action'))
checks={'Q1':flat1==idx1,'Q2':dict(flat2)==idx2,'Q3':dict(flat3)==idx3,'Q4':dict(flat4)==idx4}
timings=[]
for size in (4,8,16):
 subset=sorted({x['environment'] for x in rows})[:size]
 sql='select count(*) from trajectories where environment in ('+','.join('?' for _ in subset)+')'
 for method in ('indexed','flat'):
  vals=[]
  for _ in range(7):
   st=time.perf_counter(); (indexed(sql,subset) if method=='indexed' else sum(x['environment'] in subset for x in rows)); vals.append((time.perf_counter()-st)*1000)
  timings.append({'size':size,'method':method,'median_ms':statistics.median(vals),'iqr_ms':max(vals)-min(vals)})
db.close(); out={'query_equality':checks,'all_equal':all(checks.values()),'timings':timings,'rows':len(rows),'indexed_bytes':(outdir/'trajectory_index.sqlite').stat().st_size}
(outdir/'data_system_audit.json').write_text(json.dumps(out,indent=2),encoding='utf-8');print(json.dumps(out,indent=2))

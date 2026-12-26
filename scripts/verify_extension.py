from pathlib import Path
import json,sys
from collections import Counter
def load(p): return [json.loads(x) for x in Path(p).read_text(encoding='utf-8').splitlines() if x.strip()]
def verify(prod,rep=None):
    r=load(prod); e=[]
    if len(r)!=3072:e.append('production_count')
    ids=[x.get('trajectory_id') for x in r]
    if len(ids)!=len(set(ids)):e.append('duplicate_ids')
    if any(not x.get('j1_raw') or not x.get('j2_raw') for x in r):e.append('missing_response')
    if len(Counter(x.get('environment') for x in r))!=12:e.append('environment_coverage')
    if Counter(x.get('packet') for x in r)!=Counter({'P0':768,'P1':768,'P2':768,'P3':768}):e.append('packet_coverage')
    if len({x.get('environment') for x in r if x.get('route')})!=6 or sum(bool(x.get('route')) for x in r)!=1536:e.append('strict_route_matrix')
    allowed_status={'STAYED','UNAVAILABLE','REJECTED','VISITED'}
    if any(x.get('sim',{}).get('status') not in allowed_status for x in r):e.append('null_or_unknown_status')
    if any(x.get('sim',{}).get(k) not in (0,1) for x in r for k in ('origin_availability','local_availability','origin_vulnerability','local_vulnerability')):e.append('invalid_state_label')
    if rep:
        q=load(rep)
        if len(q)!=384:e.append('replication_count')
        if len({x.get('trajectory_id') for x in q})!=len(q):e.append('replication_duplicates')
    return not e,e
if __name__=='__main__':
    ok,e=verify(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else None);print(json.dumps({'ok':ok,'errors':e}));raise SystemExit(0 if ok else 2)

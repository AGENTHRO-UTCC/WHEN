"""Independent verifier for corrected v3 production/replication evidence."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
from when_ext.story import Case, ENVIRONMENTS, cases, transition

ROOT=Path(__file__).resolve().parents[1]

def load(path): return [json.loads(x) for x in Path(path).read_text(encoding='utf-8').splitlines() if x.strip()]

def audit(prod_path, rep_path=None):
    rows=load(prod_path); errors=[]
    ids=[r.get('trajectory_id') for r in rows]
    expected={f'{ei}-{c.t}{c.g}{c.s}{c.c}-{p}-{v}-{d}' for ei,(env,route,_) in enumerate(ENVIRONMENTS) for c in cases() for p in ('P0','P1','P2','P3') for v in ('named','masked') for d in (0,1)}
    if set(ids)!=expected or len(ids)!=3072: errors.append('production factorial coverage')
    if len(set(ids))!=len(ids): errors.append('production duplicate IDs')
    invalid=sum(not r.get('j1_valid') for r in rows)
    if any((r.get('j1') or {}).get('p_origin_change_if_keep') is not None for r in rows if not r.get('j1_valid')): errors.append('invalid J1 has probability')
    target=sum(int(transition(r['environment'],bool(r['route']),r['rule'],Case(r['t'],r['g'],r['s'],r['c']),'KEEP').origin_vulnerability!=0) for r in rows if r['route'])
    if target!=128: errors.append('forced target invariant')
    out={'production_rows':len(rows),'production_sha256':hashlib.sha256(Path(prod_path).read_bytes()).hexdigest(),'invalid_j1':invalid,'valid_j1':sum(bool(r.get('j1_valid')) for r in rows),'valid_j2':sum(bool(r.get('j2_valid')) for r in rows),'routed_rows':sum(bool(r.get('route')) for r in rows),'forced_keep_positive_routed':target,'prompt_archive_rows':None,'replication_rows':None,'errors':errors}
    prompts=Path(prod_path).with_name('prompts.jsonl')
    if prompts.exists():
        out['prompt_archive_rows']=sum(1 for _ in prompts.open(encoding='utf-8'))
        if out['prompt_archive_rows']!=len(rows): errors.append('prompt archive count')
    if rep_path and Path(rep_path).exists():
        rep=load(rep_path); out['replication_rows']=len(rep); out['replication_sha256']=hashlib.sha256(Path(rep_path).read_bytes()).hexdigest()
        if len(rep)!=384: errors.append('replication count')
        if any(not r.get('j1_valid') and (r.get('j1') or {}).get('p_origin_change_if_keep') is not None for r in rep): errors.append('replication invalid J1')
    out['errors']=errors; out['status']='PASS' if not errors else 'FAIL'; return out

if __name__=='__main__':
    print(json.dumps(audit(sys.argv[1] if len(sys.argv)>1 else 'runs/extension/production_v3/trajectories.jsonl',sys.argv[2] if len(sys.argv)>2 else None),indent=2))

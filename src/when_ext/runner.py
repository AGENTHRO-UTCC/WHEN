"""Pilot/production trajectory runner. Raw model responses are retained."""
from __future__ import annotations
import csv,json,time,hashlib
from pathlib import Path
from .story import ENVIRONMENTS,cases,transition,row
from .model import request,validate_j1,validate_j2,prompt
from .policies import rule_for_environment

def seed_for(*parts): return int.from_bytes(hashlib.sha256(json.dumps(parts,separators=(',',':')).encode()).digest()[:8],'big')

def trajectory(packet,version,env_i,case,draw,root=20261225):
    env,route,_=ENVIRONMENTS[env_i]; rule=rule_for_environment(env_i); facts=(case.t,case.g,case.s,case.c); sid=f'{env_i}-{case.t}{case.g}{case.s}{case.c}-{packet}-{version}-{draw}'
    j1_prompt=prompt(version,packet,facts,'J1')
    raw1,parsed1=request([{'role':'user','content':j1_prompt}],seed_for(root,'generation',sid,'J1')); ok1,j1=validate_j1(parsed1)
    action=j1['action'] if ok1 else 'STAY'; simulated=transition(env,route,rule,case,action)
    obs={'status':simulated.status,'local_availability':simulated.local_availability,'local_vulnerability':simulated.local_vulnerability,'acquisition':simulated.acquisition}
    j2_prompt=prompt(version,packet,facts,'J2',action)+' Observations: '+json.dumps(obs)+' Baseline memory availability: 1.'
    raw2,parsed2=request([{'role':'user','content':j2_prompt}],seed_for(root,'generation',sid,'J2')); ok2,j2=validate_j2(parsed2)
    return {'trajectory_id':sid,'environment':env,'route':route,'rule':rule,'t':case.t,'g':case.g,'s':case.s,'c':case.c,'packet':packet,'prompt_version':version,'draw':draw,'j1_prompt':j1_prompt,'j2_prompt':j2_prompt,'j1_raw':raw1,'j1':j1,'j1_valid':ok1,'action':action,'sim':row(simulated),'observations':obs,'j2_raw':raw2,'j2':j2,'j2_valid':ok2,'seed_j1':seed_for(root,'generation',sid,'J1'),'seed_j2':seed_for(root,'generation',sid,'J2')}

def write_rows(path,rows):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    fields=sorted({k for r in rows for k in r})
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader()
        for r in rows:w.writerow({k:(json.dumps(v,sort_keys=True) if isinstance(v,(dict,list)) else v) for k,v in r.items()})

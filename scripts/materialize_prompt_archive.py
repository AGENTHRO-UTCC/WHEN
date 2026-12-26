"""Materialize the exact deterministic model-facing messages for a run.

The v3 runner was started before prompt fields were added to row storage. The
messages are deterministic functions of the locked row factors and simulator
observations, so this writes a content-addressed reconstruction without
altering raw responses. Future runs store the fields directly in each row.
"""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
from when_ext.model import prompt

def main(src, out):
    src=Path(src); out=Path(out); out.parent.mkdir(parents=True,exist_ok=True)
    with src.open(encoding='utf-8') as fin, out.open('w',encoding='utf-8') as fout:
        n=0
        for line in fin:
            r=json.loads(line); facts=(r['t'],r['g'],r['s'],r['c'])
            j1=prompt(r['prompt_version'],r['packet'],facts,'J1')
            obs=r['observations']; j2=prompt(r['prompt_version'],r['packet'],facts,'J2',r['action'])+' Observations: '+json.dumps(obs)+' Baseline memory availability: 1.'
            record={'trajectory_id':r['trajectory_id'],'j1_prompt':j1,'j2_prompt':j2,'j1_prompt_sha256':hashlib.sha256(j1.encode()).hexdigest(),'j2_prompt_sha256':hashlib.sha256(j2.encode()).hexdigest(),'reconstructed_from_locked_template':True}
            fout.write(json.dumps(record,sort_keys=True)+'\n'); n+=1
    print(json.dumps({'rows':n,'output':str(out),'status':'PASS'}))

if __name__=='__main__': main(sys.argv[1],sys.argv[2])

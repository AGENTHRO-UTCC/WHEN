"""Render the measured architecture/scalability figures from JSON evidence."""
from __future__ import annotations
import json
from pathlib import Path
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
FIG=ROOT/'paper/ssdbm2027/figures'; FIG.mkdir(parents=True,exist_ok=True)

def save(fig, name):
    fig.tight_layout();
    for ext in ('pdf','svg','png'): fig.savefig(FIG/(name+'.'+ext),dpi=300)
    plt.close(fig)

def main():
    ab=json.loads((ROOT/'runs/extension/ablation_v3/architecture_ablation.json').read_text())
    names=['basic_event_log','provenance_aware','full_when_verification']; labels=['basic','provenance','full WHEN']
    build=[next(x for x in ab['records'] if x['level']==n)['build']['build_ms'] for n in names]
    query=[next(x for x in ab['records'] if x['level']==n)['query']['median_ms'] for n in names]
    fig,ax=plt.subplots(figsize=(6.5,3.2)); x=range(3); w=.36; ax.bar([i-w/2 for i in x],build,w,label='build ms'); ax.bar([i+w/2 for i in x],query,w,label='Q1--Q4 median ms'); ax.set_xticks(list(x),labels); ax.set_ylabel('milliseconds'); ax.set_title('Architecture ablation on 3,072 rows'); ax.legend(); save(fig,'F11_architecture_ablation')
    sc=json.loads((ROOT/'runs/extension/scalability_v3/scalability_benchmark.json').read_text())['results']; sizes=[r['records'] for r in sc]
    fig,ax=plt.subplots(figsize=(6.5,3.2));
    for fmt,color in [('JSONL','#4c78a8'),('SQLite','#f58518'),('Parquet','#54a24b')]: ax.plot(sizes,[r['formats'][fmt]['query']['median_ms'] for r in sc],'.-',label=fmt,color=color)
    ax.set_xscale('log'); ax.set_yscale('log'); ax.set_xlabel('records (3,072 original; larger synthetic)'); ax.set_ylabel('median Q1--Q4 query time (ms)'); ax.set_title('Measured storage-system scalability'); ax.legend(); save(fig,'F12_scalability')
    print(json.dumps({'figures':['F11_architecture_ablation','F12_scalability'],'status':'PASS'}))

if __name__=='__main__': main()

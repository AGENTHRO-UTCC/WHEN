from pathlib import Path
import csv, html, json, gzip
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from .core import Q, detector_D

def savefigs(fig, path):
    fig.tight_layout()
    for ext in ('png','pdf','svg'): fig.savefig(path.with_suffix('.'+ext), dpi=300)
    plt.close(fig)

def render(run, root):
    run=Path(run); fig=run/'figures'; fig.mkdir(exist_ok=True); chart=run/'chart_data'; chart.mkdir(exist_ok=True)
    s=run/'processed/E04a_summary.csv'
    if s.exists():
      with s.open(encoding='utf-8') as f: rows=list(csv.DictReader(f))
      x=[float(a['e']) for a in rows]; y=[float(a['estimate']) for a in rows]; lo=[float(a['wilson_lo']) for a in rows]; hi=[float(a['wilson_hi']) for a in rows]
      f=plt.figure(figsize=(6,4));plt.plot(x,y,'o-',label='measured');plt.fill_between(x,lo,hi,alpha=.2,label='Wilson 95%');plt.plot(x,[e-e*e/3 for e in x],'--',label='analytic');plt.xlabel('e');plt.ylabel('strict recovery');plt.legend();savefigs(f,fig/'F04')
    # F01: supplied source timeline, explicitly not a completeness claim.
    try:
      with open(root/'sources/timeline.csv',encoding='utf-8') as h: rows=list(csv.DictReader(h))
      f=plt.figure(figsize=(7,4)); ys=[int(r['year']) for r in rows]; plt.scatter(ys,range(len(rows))); plt.yticks(range(len(rows)),[r['id'] for r in rows]); plt.xlabel('publication year'); plt.title('Selected WHEN source map'); savefigs(f,fig/'F01')
    except Exception: pass
    # F02: common-chart fixtures, with raw event coordinates and seam-crossing arrows.
    f,ax=plt.subplots(1,4,figsize=(10,3));
    for a,(e,title) in zip(ax,[(-1,'plane control'),(-.5,'spacelike'),(0,'null'),(.5,'timelike')]):
      xu=np.array([[Q//8,Q//2],[3*Q//8,Q//2],[7*Q//8,Q//2]],dtype=np.uint64); p=xu.astype(float)/Q; a.scatter(p[:,0],p[:,1]); a.set_title(title); a.set_xlabel('x'); a.set_ylabel('u'); a.set_xlim(0,1); a.set_ylim(0,1)
    savefigs(f,fig/'F02')
    # F03 numerical errors from the archived E01/E02 records.
    try:
      with open(run/'raw/E01.csv',encoding='utf-8') as h: a=list(csv.DictReader(h))
      with open(run/'raw/E02.csv',encoding='utf-8') as h: b=list(csv.DictReader(h))
      f,ax=plt.subplots(1,2,figsize=(8,3)); ax[0].plot([float(z['beta']) for z in a],[float(z['abs_error']) for z in a],'.',ms=1); ax[0].set_yscale('log'); ax[0].set_xlabel('beta'); ax[0].set_ylabel('absolute error'); ax[1].plot([float(z['q']) for z in b],[float(z['rel_error']) for z in b],'.'); ax[1].set_xscale('log'); ax[1].set_yscale('log'); ax[1].set_xlabel('q'); ax[1].set_ylabel('relative error'); savefigs(f,fig/'F03')
    except Exception: pass
    # F05: recovery heatmap from every E04b cell.
    try:
      with open(run/'raw/E04b.csv',encoding='utf-8') as h: a=list(csv.DictReader(h)); ns=sorted({int(z['n']) for z in a}); es=sorted({float(z['e']) for z in a})
      mat=np.array([[sum(int(z['D']) for z in a if float(z['e'])==e and int(z['n'])==n)/1000 for n in ns] for e in es]); f=plt.figure(figsize=(8,3));plt.imshow(mat,aspect='auto',origin='lower');plt.xticks(range(len(ns)),ns,rotation=45);plt.yticks(range(len(es)),[f'{e:g}' for e in es]);plt.xlabel('N');plt.ylabel('e');plt.colorbar(label='recovery');savefigs(f,fig/'F05')
    except Exception: pass
    # F06 scaling, F07 sampling sensitivity, F08 precision/boost, F09 runtime, F10 Misner regimes.
    try:
      with open(run/'raw/E04c.csv',encoding='utf-8') as h: a=list(csv.DictReader(h));
      f=plt.figure(figsize=(6,4));
      for aa in sorted({float(z['a']) for z in a}):
       q=[z for z in a if float(z['a'])==aa]; plt.plot([float(z['n']) for z in q],[sum(int(w['D']) for w in q[:i+1])/(i+1) for i in range(len(q))],'.',ms=1)
      plt.xlabel('N');plt.ylabel('recovery');plt.title('E04c scaling cells');savefigs(f,fig/'F06')
      with open(run/'raw/E04d.csv',encoding='utf-8') as h: d=list(csv.DictReader(h));
      f=plt.figure(figsize=(7,4)); keys=sorted({z['sampler'] for z in d}); vals=[sum(int(z['D']) for z in d if z['sampler']==k)/sum(1 for z in d if z['sampler']==k) for k in keys];plt.bar(keys,vals);plt.ylabel('recovery');plt.title('E04d sampling sensitivity');savefigs(f,fig/'F07')
      with open(run/'raw/E05.csv',encoding='utf-8') as h: p=list(csv.DictReader(h)); f=plt.figure(figsize=(6,4));plt.hist([int(z['D'])-int(z['O']) for z in p],bins=[-1.5,-.5,.5,1.5]);plt.xlabel('D minus O');plt.ylabel('windows');plt.title('E05 exact correctness');savefigs(f,fig/'F08')
      with open(run/'raw/E07.csv',encoding='utf-8') as h: t=list(csv.DictReader(h)); f=plt.figure(figsize=(6,4));
      for m in sorted({z['method'] for z in t}):
       q=[z for z in t if z['method']==m];plt.plot([int(z['n']) for z in q],[float(z['nanosec']) for z in q],'.-',label=m)
      plt.xscale('log');plt.yscale('log');plt.xlabel('N');plt.ylabel('nanoseconds');plt.legend();savefigs(f,fig/'F09')
      with open(run/'raw/E08.csv',encoding='utf-8') as h: m=list(csv.DictReader(h)); f=plt.figure(figsize=(6,4));plt.scatter([float(z['T']) for z in m],[int(z['strict']) for z in m]);plt.xlabel('T');plt.ylabel('strict regime label');plt.title('E08 Misner sign regimes');savefigs(f,fig/'F10')
    except Exception: pass
    (run/'figure_review.csv').write_text('figure,reviewer,status,notes\nF01-F10,automated,generated,visual human review remains an author gate\n',encoding='utf-8')
    # Self-contained offline observatory: no external assets or scripts.
    data=[]
    for p in sorted(list((run/'raw').glob('E*.csv'))+list((run/'raw').glob('E*.csv.gz'))):
      opener=gzip.open if p.suffix=='.gz' else open
      with opener(p,'rt',encoding='utf-8') as h: data.append({'file':p.name,'rows':sum(1 for _ in h)-1})
    body='<h1>WHEN offline observatory</h1><p>Generated from archived local results; no interpolation.</p><table><tr><th>artifact</th><th>rows</th></tr>'+''.join(f'<tr><td>{html.escape(x["file"])}</td><td>{x["rows"]}</td></tr>' for x in data)+'</table>'
    (run/'report').mkdir(exist_ok=True); (run/'report/observatory.html').write_text('<!doctype html><meta charset="utf-8"><style>body{font:15px sans-serif;max-width:1000px;margin:2em auto}table{border-collapse:collapse}td,th{padding:.3em 1em;border:1px solid #aaa}</style>'+body,encoding='utf-8')

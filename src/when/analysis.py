from pathlib import Path
import csv, json, math, statistics, gzip
from .io import write_json
from .core import stream_seed

def read(path):
    if not path.exists() and path.suffix=='.csv': path=path.with_suffix('.csv.gz')
    opener=gzip.open if str(path).endswith('.gz') else open
    with opener(path,'rt',encoding='utf-8') as f:return list(csv.DictReader(f))

def wilson(k,n,z=1.95996398454):
    if not n:return None,None
    p=k/n; den=1+z*z/n; c=(p+z*z/(2*n))/den; h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den; return c-h,c+h

def analyze(run):
    raw=Path(run)/'raw'; proc=Path(run)/'processed'; proc.mkdir(exist_ok=True)
    claims=[]
    e1=read(raw/'E01.csv'); e2=read(raw/'E02.csv')
    for name,rows in [('E01',e1),('E02',e2)]:
        errs=[float(x['abs_error']) for x in rows]; rel=[float(x['rel_error']) for x in rows]
        claims.append(dict(claim_id=name+'-error',metric='MAE',estimate=sum(errs)/len(errs),max=max(errs),relative_max=max(rel),n=len(rows),unit='seconds' if name=='E01' else 'dimensionless'))
    e4a=read(raw/'E04a.csv'); by={}
    for x in e4a: by.setdefault(x['e'],[]).append(int(x['truth']))
    out=[]
    for e,vals in by.items():
        k=sum(vals); lo,hi=wilson(k,len(vals)); p=float(e)-float(e)**2/3 if 0<=float(e)<=1 else None
        out.append(dict(e=e,n=len(vals),k=k,estimate=k/len(vals),wilson_lo=lo,wilson_hi=hi,analytic_p=p))
    with (proc/'E04a_summary.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=out[0].keys());w.writeheader();w.writerows(out)
    e4b=read(raw/'E04b.csv'); n95=[]
    for e in sorted(set(x['e'] for x in e4b),key=float):
        reps=sorted(set(x['replicate'] for x in e4b if x['e']==e)); first=[]
        for r in reps:
            rr=[x for x in e4b if x['e']==e and x['replicate']==r and int(x['D'])]
            first.append(int(rr[0]['n']) if rr else None)
        n95.append(dict(e=e,replicates=len(first),reached=sum(x is not None for x in first),censored=sum(x is None for x in first),median_first=(statistics.median([x for x in first if x is not None]) if any(x is not None for x in first) else None)))
    with (proc/'E04b_n95.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=n95[0].keys());w.writeheader();w.writerows(n95)
    # Prespecified whole-path bootstrap; prefixes are sampled as paths, never as independent rows.
    boot=[]
    import random
    bypath={}
    for x in e4b: bypath.setdefault((x['e'],x['replicate']),[]).append(x)
    for ei,e in enumerate(sorted(by, key=float)):
        paths=[]
        for r in sorted({k[1] for k in bypath if k[0]==e}):
            vals=[int(x['n']) if int(x['D']) else None for x in sorted(bypath[(e,r)],key=lambda z:int(z['n']))]
            paths.append(next((v for v in vals if v is not None),None))
        for b in range(2000):
            rng=random.Random(stream_seed(20261225,'E04b-bootstrap',e,b)); sample=[paths[rng.randrange(len(paths))] for _ in paths]
            observed=[x for x in sample if x is not None]
            boot.append(dict(e=e,bootstrap=b,median_n95='' if not observed else statistics.median(observed),censored=sum(x is None for x in sample)))
    with (proc/'E04b_bootstrap.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=boot[0].keys());w.writeheader();w.writerows(boot)
    # Paired exact contingency summaries against O and the independent integer C detector.
    e5=read(raw/'E05.csv'); m=[]
    for col in ('float32','float64'):
        discord=[x for x in e5 if int(x[col])!=int(x['O'])]; b=sum(int(x[col])==0 and int(x['O'])==1 for x in discord); c=len(discord)-b
        tail=sum(math.comb(len(discord),k) for k in range(min(b,c)+1))/2**len(discord) if discord else 1
        m.append(dict(comparison=col+'_vs_O',discordant=len(discord),b=b,c=c,two_sided_p=min(1,2*tail),status='descriptive; O truth'))
    discord=[x for x in e5 if int(x['float64'])!=int(x['C'])]
    b=sum(int(x['float64'])==0 and int(x['C'])==1 for x in discord); c=len(discord)-b
    tail=sum(math.comb(len(discord),k) for k in range(min(b,c)+1))/2**len(discord) if discord else 1
    m.append(dict(comparison='float64_vs_C',discordant=len(discord),b=b,c=c,two_sided_p=min(1,2*tail),status='independent exact integer detector'))
    with (proc/'E05_mcnemar.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=m[0].keys());w.writeheader();w.writerows(m)
    claims.extend([dict(claim_id='E04a-'+str(x['e']),metric='strict_recovery',estimate=x['estimate'],uncertainty=f"Wilson {x['wilson_lo']}..{x['wilson_hi']}",denominator=x['n']) for x in out])
    write_json(proc/'claims.json',claims)
    return claims

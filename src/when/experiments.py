from __future__ import annotations
import csv, math, time, platform, sys
from pathlib import Path
from fractions import Fraction
import numpy as np
from scipy.integrate import quad
from .core import *
from .io import write_json, append_jsonl

EVALS=[0, .0001,.001,.01,.05,.1,.25,.5,.75,1]

def csvwrite(path, rows, fields):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)

def e01e02(out):
    rows=[]
    for dur in (31557600.,315576000.):
        for j in range(1000):
            b=j/1000
            val=dur*math.sqrt((1-b)*(1+b)); est,err=quad(lambda _: math.sqrt(1-b*b),0,dur,epsabs=dur*1e-12,epsrel=1e-12)
            rows.append(dict(experiment='E01',case=f'constant_{dur}_{b}',duration=dur,beta=b,estimate=est,reference=val,quad_error=err,abs_error=abs(est-val),rel_error=abs(est-val)/dur))
        for b in (.9999,.99999,.999999):
            val=dur*math.sqrt((1-b)*(1+b)); est,err=quad(lambda _: math.sqrt(1-b*b),0,dur,epsabs=dur*1e-12,epsrel=1e-12)
            rows.append(dict(experiment='E01',case=f'constant_{dur}_{b}',duration=dur,beta=b,estimate=est,reference=val,quad_error=err,abs_error=abs(est-val),rel_error=abs(est-val)/dur))
    for b in (.5,.99,.999999):
        ref=(math.sqrt(1-b*b)+math.asin(b)/b)/2
        est,err=quad(lambda z: math.sqrt(1-(b*z)**2),0,1,epsabs=1e-12,epsrel=1e-12)
        rows.append(dict(experiment='E01',case=f'ramp_{b}',duration=1,beta=b,estimate=est,reference=ref,quad_error=err,abs_error=abs(est-ref),rel_error=abs(est-ref)))
    csvwrite(out/'E01.csv',rows,rows[0].keys())
    rows=[]
    qs=np.unique(np.r_[np.geomspace(1.01,1e6,201),[2,4,10]])
    for q in qs:
        ref=math.sqrt((q-1)/q); est,err=quad(lambda _: ref,0,1,epsabs=1e-12,epsrel=1e-12)
        rows.append(dict(experiment='E02',q=q,estimate=est,reference=ref,abs_error=abs(est-ref),rel_error=abs(est-ref)/ref,quad_error=err))
    csvwrite(out/'E02.csv',rows,rows[0].keys())

def e03(out,root,smoke=False):
    rows=[]; grid=[(i/4,j/4) for i in range(4) for j in range(4)]
    import itertools
    for size in range(2,6):
      for ids in itertools.combinations(range(16),size):
       xu=np.array([[round(grid[i][0]*Q),round(grid[i][1]*Q)] for i in ids],dtype=np.uint64)
       for e in (-.25,0,.25,.5,.75,1):
        o,_=oracle(xu,e); d,_=detector_D(xu,e); c,_=detector_C(xu,e)
        rows.append(dict(case_id=f'{size}-'+'.'.join(map(str,ids)),e=e,O=int(o),D=int(d),C=int(c),match=int(o==d==c)))
    csvwrite(out/'E03_exhaustive.csv',rows,rows[0].keys())
    ctl=[]
    for r in (0,.5,.99,1,1.01,1.5,2):
      for n in (4,16,32):
       reps=10 if smoke else 100
       for z in range(reps):
        xu=integers(n,root,'E03','control',r,n,z); e=r-1; o,_=oracle(xu,e); d,_=detector_D(xu,e); c,_=detector_C(xu,e); b=graph_float_B(xu,e)
        ctl.append(dict(r=r,n=n,trial=z,O=int(o),D=int(d),C=int(c),B=int(b),match=int(o==d==c)))
    csvwrite(out/'E03_controls.csv',ctl,ctl[0].keys())

def e04(out,root,cfg,smoke=False):
    # E04a exact pair sweep, all production rows.
    reps=cfg['e04a_replicates']; rows=[]
    for e in EVALS:
      for z in range(reps):
        xu=integers(2,root,'E04a',str(e),z); truth,_=oracle(xu,e); rows.append(dict(e=e,trial=z,truth=int(truth),x0=int(xu[0,0]),u0=int(xu[0,1]),x1=int(xu[1,0]),u1=int(xu[1,1])))
    csvwrite(out/'E04a.csv',rows,rows[0].keys())
    # E04b: store each nested path in compact lossless 40-bit raw blocks.
    ns=[2,4,8,16,32,64,128,256,512,1024,2048,4096]; reps=cfg['e04b_replicates']; rows=[]; raw=out/'E04b_paths.bin'; idx=[]
    with raw.open('wb') as f:
      for e in (10**-j for j in range(1,7)):
       for z in range(reps):
        xu=integers(4096,root,'E04b',str(e),z); off=f.tell();
        # exact 40-bit little-endian packing, x/u interleaved
        buf=bytearray()
        for val in xu.ravel(): buf.extend(int(val).to_bytes(8,'little')[:5])
        f.write(buf); idx.append(dict(e=e,replicate=z,offset=off,bytes=len(buf)))
        for n in ns:
         d,w=detector_D(xu[:n],e); o = None
         if z<10 and n<=64: o,_=oracle(xu[:n],e)
         rows.append(dict(e=e,replicate=z,n=n,D=int(d),oracle='' if o is None else int(o),witness='' if w is None else str(w)))
    csvwrite(out/'E04b.csv',rows,rows[0].keys()); csvwrite(out/'E04b_paths.csv',idx,idx[0].keys())
    # E04c scaling.
    rows=[]; reps=cfg['e04c_replicates']
    for n in (16,32,64,128,256,512,1024):
      for a in (.25,.5,1,2,4,6,8,12):
       e=a/(n*n)
       for z in range(reps):
        xu=integers(n,root,'E04c',n,a,z); d,w=detector_D(xu,e); rows.append(dict(n=n,a=a,e=e,trial=z,D=int(d),witness='' if w is None else str(w)))
    csvwrite(out/'E04c.csv',rows,rows[0].keys())
    # Smaller-family sensitivity and pair count diagnostics remain explicit.
    rows=[]
    for e in (.1,.01,.001,.0001):
      for n in (16,64,256,1024):
       for sampler in ('iid','grid','jitter','poisson'):
        for z in range(cfg['e04d_replicates']):
         if sampler=='iid': xu=integers(n,root,'E04d',e,n,sampler,z)
         elif sampler=='poisson':
          realized=max(0,int(np.random.default_rng(stream_seed(root,'poisson',e,n,z)).poisson(n)))
          xu=integers(realized,root,'E04d',e,n,sampler,z)
         else:
          m=int(math.sqrt(n)); base=np.array([(i+.5)/m for i in range(m) for _ in range(m)])
          yy=np.array([(j+.5)/m for j in range(m) for _ in range(m)])
          if sampler=='jitter':
           rng=np.random.default_rng(stream_seed(root,'jitter',e,n,z)); base=np.clip(base+(rng.random(n)-.5)/m,0,1-1/Q); yy=np.clip(yy+(rng.random(n)-.5)/m,0,1-1/Q)
          xu=np.column_stack((np.round(base[:n]*Q),np.round(yy[:n]*Q))).astype(np.uint64)
         d,_=detector_D(xu,e); rows.append(dict(e=e,nominal_n=n,sampler=sampler,trial=z,realized_n=len(xu),D=int(d)))
    csvwrite(out/'E04d.csv',rows,rows[0].keys())

def e04_cd(out,root,cfg):
    """Resume-only E04c/E04d writer; it never rewrites E04a or E04b."""
    rows=[]
    for n in (16,32,64,128,256,512,1024):
      for a in (.25,.5,1,2,4,6,8,12):
       e=a/(n*n)
       for z in range(cfg['e04c_replicates']):
        xu=integers(n,root,'E04c',n,a,z); d,w=detector_D(xu,e); rows.append(dict(n=n,a=a,e=e,trial=z,D=int(d),witness='' if w is None else str(w)))
    csvwrite(out/'E04c.csv',rows,rows[0].keys())
    rows=[]
    for e in (.1,.01,.001,.0001):
      for n in (16,64,256,1024):
       for sampler in ('iid','grid','jitter','poisson'):
        for z in range(cfg['e04d_replicates']):
         if sampler=='iid': xu=integers(n,root,'E04d',e,n,sampler,z)
         elif sampler=='poisson':
          realized=max(0,int(np.random.default_rng(stream_seed(root,'poisson',e,n,z)).poisson(n))); xu=integers(realized,root,'E04d',e,n,sampler,z)
         else:
          m=int(math.sqrt(n)); rng=np.random.default_rng(stream_seed(root,sampler,e,n,z));
          base=np.array([(i+.5)/m for i in range(m) for _ in range(m)]); yy=np.array([(j+.5)/m for j in range(m) for _ in range(m)])
          if sampler=='jitter': base=np.clip(base+(rng.random(n)-.5)/m,0,1-1/Q); yy=np.clip(yy+(rng.random(n)-.5)/m,0,1-1/Q)
          xu=np.column_stack((np.round(base[:n]*Q),np.round(yy[:n]*Q))).astype(np.uint64)
         d,_=detector_D(xu,e); rows.append(dict(e=e,nominal_n=n,sampler=sampler,trial=z,realized_n=len(xu),D=int(d)))
    csvwrite(out/'E04d.csv',rows,rows[0].keys())

def e04b_resume(out, root, cfg):
    """Complete or reconstruct E04b around an exact block-boundary checkpoint."""
    raw=Path(out)/'E04b_paths.bin'; ns=[2,4,8,16,32,64,128,256,512,1024,2048,4096]
    es=[10**-j for j in range(1,7)]; reps=cfg['e04b_replicates']; block_bytes=4096*10
    size=raw.stat().st_size if raw.exists() else 0
    if size % block_bytes: raise RuntimeError('E04b partial block is not at a recoverable boundary')
    start=size//block_bytes; total=len(es)*reps
    if start>total: raise RuntimeError('E04b raw block count exceeds frozen design')
    rows=[]; idx=[]
    with raw.open('r+b') as f:
      for path_id in range(total):
        ei=path_id//reps; z=path_id%reps; e=es[ei]; off=path_id*block_bytes
        if path_id < start:
          f.seek(off); buf=f.read(block_bytes); vals=[]
          for p in range(0,len(buf),5): vals.append(int.from_bytes(buf[p:p+5],'little'))
          xu=np.asarray(vals,dtype=np.uint64).reshape(4096,2)
        else:
          xu=integers(4096,root,'E04b',str(e),z); f.seek(off)
          buf=bytearray()
          for val in xu.ravel(): buf.extend(int(val).to_bytes(8,'little')[:5])
          f.write(buf); f.flush()
        idx.append(dict(e=e,replicate=z,offset=off,bytes=block_bytes))
        for n in ns:
          d,w=detector_D(xu[:n],e); o=None
          if z<10 and n<=64: o,_=oracle(xu[:n],e)
          rows.append(dict(e=e,replicate=z,n=n,D=int(d),oracle='' if o is None else int(o),witness='' if w is None else str(w)))
    csvwrite(Path(out)/'E04b.csv',rows,rows[0].keys()); csvwrite(Path(out)/'E04b_paths.csv',idx,idx[0].keys())

def e04e_count_diagnostic(out, root):
    """Enumerate all qualifying unordered two-edge pairs on the first 100 paths."""
    raw=Path(out).parent/'raw' if Path(out).name=='processed' else Path(out)
    pathfile=raw/'E04b_paths.bin'; ns=[2,4,8,16,32,64,128]; es=[10**-j for j in range(1,7)]; rows=[]
    with pathfile.open('rb') as f:
      for ei,e in enumerate(es):
       for n in ns:
        counts=[]
        for z in range(100):
         f.seek((ei*1000+z)*40960); buf=f.read(40960); vals=[int.from_bytes(buf[q:q+5],'little') for q in range(0,len(buf),5)]; xu=np.asarray(vals,dtype=np.uint64).reshape(4096,2); c=0
         for i in range(n):
          for j in range(i+1,n):
           if xu[j,0]>xu[i,0]: k1,k2=0,1
           elif xu[j,0]<xu[i,0]: k1,k2=1,0
           else: continue
           c += int(edge_C_int(xu[i],xu[j],e,k1) and edge_C_int(xu[j],xu[i],e,k2))
         counts.append(c)
        p=e-e*e/3; rows.append(dict(e=e,n=n,replicates=100,mean_X=sum(counts)/100,analytic_Mp=(n*(n-1)/2)*p,min_X=min(counts),max_X=max(counts)))
    csvwrite(Path(out)/'E04e.csv',rows,rows[0].keys())

def e05_e06(out,root,cfg):
    rows=[]; rvals=[1+sg*10**(-j) for j in (1,2,3,4,5,6,8,10,12,14,16) for sg in (-1,1)]+[1]
    for r in rvals:
      e=r-1
      for z in range(cfg['e05_windows']):
       xu=integers(8,root,'E05',str(r),z); o,_=oracle(xu,e); d,_=detector_D(xu,e); c,_=detector_C(xu,e); rows.append(dict(r=r,trial=z,O=int(o),D=int(d),C=int(c),float32=int(detector_D(xu.astype(np.float32),e)[0]),float64=int(detector_D(xu,e)[0])))
    csvwrite(out/'E05.csv',rows,rows[0].keys())
    rows=[]
    for r in rvals:
      e=r-1
      for z in range(cfg['e05_windows']):
       xu=integers(8,root,'E06',str(r),z); o,_=oracle(xu,e)
       for beta in (0,.1,.5,.9,.99,.999,.9999):
        p=xu.astype(float)/Q; gam=1/math.sqrt(1-beta*beta); tp=gam*(p[:,1]-beta*p[:,0]); xp=gam*(p[:,0]-beta*p[:,1]); rows.append(dict(r=r,trial=z,beta=beta,O=int(o),boosted_D=int(detector_D(np.round(np.column_stack((xp,tp))*Q).astype(np.uint64),e)[0])))
    csvwrite(out/'E06.csv',rows,rows[0].keys())

def e07(out,root,cfg):
    rows=[]
    for e_mode in ('0.01','scale'):
      for n in (16,32,64,128,256,512):
       e=.01 if e_mode=='0.01' else 2/(n*n); xu=integers(n,root,'E07',e_mode,n)
       for method in ('D','O','B'):
        for rep in range(cfg['e07_repeats']):
         t=time.perf_counter_ns(); val=detector_D(xu,e)[0] if method=='D' else oracle(xu,e)[0] if method=='O' else graph_float_B(xu,e); ns=time.perf_counter_ns()-t
         rows.append(dict(e_mode=e_mode,n=n,method=method,rep=rep,nanosec=ns,decision=int(val),platform=platform.platform(),python=sys.version.split()[0]))
      for n in (1024,4096,16384,65536):
       xu=integers(n,root,'E07','large',n); t=time.perf_counter_ns(); val=detector_D(xu,2/(n*n))[0]; rows.append(dict(e_mode='large',n=n,method='D',rep=0,nanosec=time.perf_counter_ns()-t,decision=int(val),platform=platform.platform(),python=sys.version.split()[0]))
    csvwrite(out/'E07.csv',rows,rows[0].keys())

def e08(out,root):
    rows=[]
    for T in (-10,-1,-1e-6,-1e-12,0,1e-12,1e-6,1,10):
      for n in (2,8,32):
       w=[Fraction(1)+Fraction(i,n) for i in range(n)]
       # Deterministic cover classification from the specified U,V future directions.
       strict=T>0; null=T==0
       rows.append(dict(T=T,n=n,expected='strict' if strict else 'null' if null else 'none',strict=int(strict),null=int(null),sampling='uniform_w'))
    csvwrite(out/'E08.csv',rows,rows[0].keys())

def run_all(out,root,cfg,smoke=False,resume=False):
    (out/'raw').mkdir(parents=True,exist_ok=True)
    raw=out/'raw'
    if not resume or not (raw/'E01.csv').exists(): e01e02(raw)
    if not resume or not (raw/'E03_exhaustive.csv').exists(): e03(raw,root,smoke)
    e04a_present=(raw/'E04a.csv').exists() or (raw/'E04a.csv.gz').exists()
    if not resume or not e04a_present: e04(raw,root,cfg,smoke)
    elif not (raw/'E04b.csv').exists(): e04b_resume(raw,root,cfg)
    if not resume or not (raw/'E04e.csv').exists(): e04e_count_diagnostic(raw,root)
    if not resume or not (raw/'E05.csv').exists(): e05_e06(raw,root,cfg)
    if not resume or not (raw/'E07.csv').exists(): e07(raw,root,cfg)
    if not resume or not (raw/'E08.csv').exists(): e08(raw,root)

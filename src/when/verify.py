from pathlib import Path
import csv, json, hashlib, gzip
from .core import oracle, detector_D, integers

def count_csv(p):
    opener=gzip.open if str(p).endswith('.gz') else open
    with opener(p,'rt',encoding='utf-8') as f:return max(0,sum(1 for _ in f)-1)

def verify(run, expected='full'):
    run=Path(run); errors=[]; raw=run/'raw'
    required=['E01.csv','E02.csv','E03_exhaustive.csv','E03_controls.csv','E04b.csv','E04b_paths.bin','E04b_paths.csv','E04c.csv','E04d.csv','E04e.csv','E05.csv','E06.csv','E07.csv','E08.csv']
    for x in required:
        if not (raw/x).exists(): errors.append('missing '+x)
    if not ((raw/'E04a.csv').exists() or (raw/'E04a.csv.gz').exists()): errors.append('missing E04a.csv or E04a.csv.gz')
    if (raw/'E03_exhaustive.csv').exists() and count_csv(raw/'E03_exhaustive.csv') != 41208 and expected=='full': errors.append('E03 exhaustive row count')
    if expected=='full' and (raw/'E03_exhaustive.csv').exists():
        with (raw/'E03_exhaustive.csv').open(encoding='utf-8') as f:
            rr=csv.DictReader(f)
            if any(int(x.get('O',-1))!=int(x.get('C',-2)) for x in rr): errors.append('E03 C/O disagreement')
    counts={'E01.csv':2009,'E02.csv':204,'E03_exhaustive.csv':41208,'E03_controls.csv':2100,'E04b.csv':72000,'E04b_paths.csv':6000,'E04c.csv':56000,'E04d.csv':32000,'E04e.csv':42,'E05.csv':5888,'E06.csv':41216,'E07.csv':260,'E08.csv':27}
    for name,want in counts.items():
        p=raw/name
        if p.exists() and expected=='full' and count_csv(p)!=want: errors.append(f'{name} row count')
    e04a=raw/'E04a.csv.gz' if (raw/'E04a.csv.gz').exists() else raw/'E04a.csv'
    if e04a.exists() and expected=='full' and count_csv(e04a)!=1000000: errors.append('E04a row count')
    if (raw/'E04b_paths.bin').exists() and expected=='full' and raw.joinpath('E04b_paths.bin').stat().st_size != 6000*4096*10: errors.append('E04b raw byte count')
    if expected=='full':
        figs=list((run/'figures').glob('F*.pdf'))+list((run/'figures').glob('F*.svg'))+list((run/'figures').glob('F*.png'))
        if len(figs)!=30 or any(p.stat().st_size==0 for p in figs): errors.append('figure inventory')
        tabs=list((run/'tables').glob('T*.csv'))+list((run/'tables').glob('T*.tex'))
        if len(tabs)!=16: errors.append('table inventory')
        for p in [run/'report/INDEX.md',run/'report/RESULTS.md',run/'report/LIMITATIONS.md',run/'report/REPRODUCE.md',run/'report/observatory.html',Path('protocol.lock.json'),Path('deviations.md'),Path('references.bib')]:
            if not p.exists() or p.stat().st_size==0: errors.append('missing report artifact '+str(p))
        if Path('sources/records.jsonl').exists() and sum(1 for _ in Path('sources/records.jsonl').open(encoding='utf-8'))!=20: errors.append('source registry count')
        manifest=run/'review_bundle_manifest.json'
        if not (run/'integrity.sha256').exists() or not manifest.exists(): errors.append('integrity manifest')
        elif not all((run/x['path']).exists() and (run/x['path']).stat().st_size==x['bytes'] for x in json.loads(manifest.read_text(encoding='utf-8'))['files']): errors.append('integrity manifest file mismatch')
    # Independent spot checks with a different code path and no success flags.
    for e in (-.25,0,.25,.5,.75,1):
      for n in range(0,8):
        xu=integers(n,20261225,'verify',str(e),n); o,_=oracle(xu,e); d,_=detector_D(xu,e)
        if o!=d: errors.append(f'D/O disagreement e={e} n={n}')
    status='PASS' if not errors else 'FAIL'
    (run/'audit.json').write_text(json.dumps({'status':status,'errors':errors,'checked':'disk artifacts and independent spot checks'},indent=2),encoding='utf-8')
    return not errors,errors

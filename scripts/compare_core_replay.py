from pathlib import Path
import hashlib,json,sys

full=Path(sys.argv[1]); replay=Path(sys.argv[2]); names=sorted(p.name for p in (full/'raw').iterdir() if p.is_file())
items=[]
for name in names:
    a=full/'raw'/name; b=replay/'raw'/name
    if name=='E04a.csv.gz': a=full/'raw'/name; b=replay/'raw'/'E04a.csv'
    if not b.exists(): items.append({'file':name,'status':'missing_replay'});continue
    ha=hashlib.sha256(a.read_bytes()).hexdigest(); hb=hashlib.sha256(b.read_bytes()).hexdigest()
    if name=='E07.csv':
        import csv,io
        def stable(p):
            with p.open(encoding='utf-8') as f:
                rows=list(csv.DictReader(f))
            for r in rows: r.pop('nanosec',None); r.pop('elapsed_s',None)
            return json.dumps(rows,sort_keys=True,separators=(',',':')).encode()
        ha=hashlib.sha256(stable(a)).hexdigest(); hb=hashlib.sha256(stable(b)).hexdigest()
    if name=='E04a.csv.gz':
        import gzip
        ha=hashlib.sha256(gzip.open(a,'rb').read()).hexdigest();hb=hashlib.sha256(b.read_bytes()).hexdigest()
    items.append({'file':name,'status':'exact' if ha==hb else 'mismatch','full_sha256':ha,'replay_sha256':hb})
out={'status':'PASS' if all(x['status']=='exact' for x in items) else 'FAIL','items':items}
(replay/'replay_compare.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
(full/'core_replay_audit.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
print(json.dumps({'status':out['status'],'files':len(items)}))

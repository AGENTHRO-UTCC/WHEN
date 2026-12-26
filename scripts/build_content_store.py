from pathlib import Path
import hashlib,json,sys
root=Path('runs/extension'); prod=Path(sys.argv[1] if len(sys.argv)>1 else 'runs/extension/production_v2'); out=root/'content_store_v2';out.mkdir(exist_ok=True); index=[]
paths=list((root/'provenance').glob('*.txt'))
for line in (prod/'trajectories.jsonl').read_text(encoding='utf-8').splitlines():
 r=json.loads(line)
 for k in ('j1_raw','j2_raw'):
  b=r[k].encode();h=hashlib.sha256(b).hexdigest();p=out/h
  if not p.exists():p.write_bytes(b)
  index.append({'trajectory_id':r['trajectory_id'],'field':k,'sha256':h,'bytes':len(b)})
for p in paths:
 b=p.read_bytes();h=hashlib.sha256(b).hexdigest();target=out/h
 if not target.exists():target.write_bytes(b)
 index.append({'source_file':str(p),'sha256':h,'bytes':len(b)})
(root/'content_store_index_v2.json').write_text(json.dumps(index,indent=2),encoding='utf-8');print(len(index))

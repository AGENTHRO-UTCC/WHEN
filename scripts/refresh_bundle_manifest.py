from pathlib import Path
import hashlib,json,sys

run=Path(sys.argv[1])
mf=run/'review_bundle_manifest.json'
obj=json.loads(mf.read_text(encoding='utf-8'))
for entry in obj.get('files',[]):
    p=run/entry['path']
    if p.exists():
        entry['bytes']=p.stat().st_size
        entry['sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
mf.write_text(json.dumps(obj,indent=2),encoding='utf-8')

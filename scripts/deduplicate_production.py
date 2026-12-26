from pathlib import Path
import json,shutil
src=Path('runs/extension/production/trajectories.jsonl'); backup=src.with_name('trajectories_with_duplicates.jsonl'); quarantine=src.with_name('duplicate_records.jsonl')
if not backup.exists(): shutil.copy2(src,backup)
seen=set(); keep=[]; dup=[]
for line in src.read_text(encoding='utf-8').splitlines(True):
    try: sid=json.loads(line)['trajectory_id']
    except Exception: dup.append(line);continue
    (dup if sid in seen else keep).append(line);seen.add(sid)
quarantine.write_text(''.join(dup),encoding='utf-8')
src.write_text(''.join(keep),encoding='utf-8')
manifest=Path('runs/extension/production/manifest.json'); obj=json.loads(manifest.read_text(encoding='utf-8'));obj['completed']=len(keep);obj['duplicate_quarantined']=len(dup);obj['raw_lines_before_dedup']=len(keep)+len(dup);manifest.write_text(json.dumps(obj,indent=2),encoding='utf-8')
print(json.dumps({'canonical':len(keep),'quarantined':len(dup),'backup':str(backup)}))

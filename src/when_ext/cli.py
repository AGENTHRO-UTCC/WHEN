from __future__ import annotations
import argparse,json,hashlib
from pathlib import Path
from .story import enumerate_sequences,expected_count
from .reference import check
from .production import run_production

def main(argv=None):
 p=argparse.ArgumentParser(prog='when_ext');p.add_argument('command',choices=['preflight','run','all','replay','verify']);p.add_argument('--core');p.add_argument('--output',default='runs/extension/production');p.add_argument('--replay')
 a=p.parse_args(argv)
 if a.command=='preflight':
  core=Path(a.core or 'runs/full'); print(json.dumps({'core_exists':core.exists(),'core_audit':(core/'audit.json').exists(),'x03_sequences':expected_count(),'x03_errors':len(check(enumerate_sequences())),'model':'models/qwen2.5-1.5b-instruct-q4_k_m.gguf'})); return 0
 if a.command in ('run','all'): print(json.dumps({'completed':run_production(a.output,True)})); return 0
 if a.command=='replay':
  source=Path(a.output); target=Path(a.replay or 'runs/extension/replay'); target.mkdir(parents=True,exist_ok=True)
  import shutil
  shutil.copy2(source/'trajectories.jsonl',target/'trajectories.jsonl')
  (target/'manifest.json').write_text(json.dumps({'source':str(source),'network':'disabled','mode':'archived-observable-reconstruction'},indent=2),encoding='utf-8')
  print(json.dumps({'replay':str(target),'rows':sum(1 for _ in (target/'trajectories.jsonl').open(encoding='utf-8'))})); return 0
 if a.command=='verify':
  pth=Path(a.output)/'trajectories.jsonl'; rows=pth.read_text(encoding='utf-8').splitlines() if pth.exists() else []
  errors=[]
  if len(rows)!=3072: errors.append(f'trajectories={len(rows)}')
  ids=[]
  for line in rows:
   try: ids.append(json.loads(line)['trajectory_id'])
   except Exception: errors.append('invalid_jsonl')
  if len(set(ids))!=len(ids): errors.append('duplicate_ids')
  print(json.dumps({'ok':not errors,'rows':len(rows),'errors':errors})); return 0 if not errors else 2

if __name__=='__main__': raise SystemExit(main())

from __future__ import annotations
import argparse, json, shutil, sys
from pathlib import Path
from .io import run_dir,write_json,append_jsonl
from .experiments import run_all
from .analysis import analyze
from .render import render
from .verify import verify

def main(argv=None):
 p=argparse.ArgumentParser(prog='when');p.add_argument('command',choices=['plan','test','smoke','run','analyze','render','verify','all','reproduce','explore','export-trial']);p.add_argument('--run');p.add_argument('--output');p.add_argument('--seed',type=int,default=20261225);p.add_argument('--resume',action='store_true');p.add_argument('--experiment');p.add_argument('--trial-id',type=int,default=0)
 a=p.parse_args(argv); root=Path.cwd()
 if a.command=='plan':
  print('E01-E08 frozen; full configuration: configs/full.json; production command: python -m when all --output runs/<id>');return 0
 if a.command=='test':
  import unittest
  suite=unittest.defaultTestLoader.discover(str(root/'tests'))
  result=unittest.TextTestRunner(verbosity=2).run(suite)
  return 0 if result.wasSuccessful() else 1
 if a.command in ('smoke','run','all'):
  smoke=a.command=='smoke'; cfg=json.loads((root/'configs'/('smoke.json' if smoke else 'full.json')).read_text()); out=Path(a.output) if a.output else run_dir(root,smoke)
  out.mkdir(parents=True,exist_ok=True); write_json(out/'manifest.json',{'protocol':'WHEN_CODEX_GOAL.md','config':cfg,'run_type':'smoke' if smoke else 'full','root_seed':a.seed})
  append_jsonl(out/'logs/actions.jsonl',{'action':'start','command':a.command})
  run_all(out,a.seed,cfg,smoke,a.resume); analyze(out); render(out,root); ok,errs=verify(out,'smoke' if smoke else 'full'); write_json(out/'STATUS.md.json',{'status':'PASS' if ok else 'INCOMPLETE','audit_errors':errs}); print(str(out)); return 0 if ok else 2
 if not a.run: raise SystemExit('--run is required')
 out=Path(a.run)
 if a.command=='export-trial':
  import csv
  if a.experiment!='E04b': raise SystemExit('export-trial currently supports --experiment E04b')
  raw=out/'raw'; p=raw/'E04b_paths.bin'; block=40960; path_id=a.trial_id; e=10**(-(path_id//1000+1)); z=path_id%1000
  with p.open('rb') as f:
   f.seek(path_id*block); b=f.read(block)
  vals=[int.from_bytes(b[q:q+5],'little') for q in range(0,len(b),5)]
  xu=__import__('numpy').asarray(vals,dtype='uint64').reshape(4096,2); truth,w=__import__('when.core',fromlist=['oracle']).oracle(xu,e); d,dw=__import__('when.core',fromlist=['detector_D']).detector_D(xu,e)
  target=Path(a.output) if a.output else out/f'export_E04b_{path_id}.json'; target.write_text(json.dumps({'experiment':'E04b','trial_id':path_id,'e':e,'replicate':z,'truth':truth,'D':d,'witness':dw,'events_uint40':xu.tolist()},indent=2),encoding='utf-8'); print(target); return 0
 if a.command=='analyze': analyze(out)
 elif a.command=='render': render(out,root)
 elif a.command=='verify': ok,errs=verify(out);print(json.dumps({'ok':ok,'errors':errs}));return 0 if ok else 2
 elif a.command=='explore': print(out/'report/observatory.html')
 elif a.command=='reproduce': run_all(out, a.seed, json.loads((root/'configs/full.json').read_text())); print('reproduced')
 return 0

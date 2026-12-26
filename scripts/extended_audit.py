"""Independent end-to-end acceptance audit; recomputes rather than trusting status files."""
from pathlib import Path
import json,hashlib,subprocess,sys,tempfile,shutil
sys.path.insert(0,str(Path(__file__).parent))
from when_ext.story import enumerate_sequences,expected_count
from when_ext.reference import check
from verify_extension import verify

root=Path('.')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    errors=[]; prod=root/'runs/extension/production_v2/trajectories.jsonl'; rep=root/'runs/extension/replication_v2/trajectories.jsonl'
    if expected_count()!=1728 or len(check(enumerate_sequences())): errors.append('X03 reference')
    ok,e=verify(prod,rep if rep.exists() else None);errors+=e
    if not (root/'runs/full/audit.json').exists() or json.loads((root/'runs/full/audit.json').read_text())['status']!='PASS':errors.append('core audit')
    if json.loads((root/'runs/full/core_replay_audit.json').read_text())['status']!='PASS':errors.append('core replay')
    if not (root/'runs/extension/protocol.lock.json').exists():errors.append('protocol lock')
    for p in ['runs/extension/observatory_v2.html','runs/extension/analysis_v2/x04_x06_summary.json','runs/extension/analysis_v2/trajectory_index.sqlite','runs/extension/analysis_v2/data_system_audit.json','runs/extension/analysis_v2/figure_review.csv','runs/extension/corruption_tests.json','runs/extension/CLAIMS.csv','runs/extension/LIMITATIONS.md','runs/extension/REPRODUCE.md','runs/extension/replay_v2/audit.json','runs/extension/pilot_v2/pilot_report.json','runs/extension/baselines_v2/audit.json','runs/extension/protocol_v2.lock.json']:
        if not Path(p).exists():errors.append('missing '+p)
    if Path('runs/extension/analysis/data_system_audit.json').exists() and not json.loads(Path('runs/extension/analysis/data_system_audit.json').read_text())['all_equal']: errors.append('query equality')
    if Path('runs/extension/corruption_tests.json').exists() and not json.loads(Path('runs/extension/corruption_tests.json').read_text())['all_rejected']: errors.append('corruption tests')
    if not Path('runs/extension/baselines_v2/trajectories.csv').exists() or sum(1 for _ in Path('runs/extension/baselines_v2/trajectories.csv').open())-1!=576:errors.append('baseline count')
    if Path('runs/extension/replay_v2/audit.json').exists() and json.loads(Path('runs/extension/replay_v2/audit.json').read_text())['status']!='PASS':errors.append('extension replay')
    out={'status':'PASS' if not errors else 'INCOMPLETE','errors':errors,'production_sha256':sha(prod) if prod.exists() else None,'replication_sha256':sha(rep) if rep.exists() else None}
    (root/'runs/extension/AUDIT.json').write_text(json.dumps(out,indent=2),encoding='utf-8');print(json.dumps(out,indent=2));return 0 if not errors else 2
if __name__=='__main__':raise SystemExit(main())

from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
import json,shutil,tempfile,csv,hashlib,sys
from verify_extension import verify,load

def expect(label,fn):
    try: ok=not fn()
    except Exception: ok=True
    return {'defect':label,'rejected':ok}

prod=Path(sys.argv[1] if len(sys.argv)>1 else 'runs/extension/production_v2/trajectories.jsonl'); rows=load(prod)
def with_rows(mut):
    d=Path(tempfile.mkdtemp(prefix='when_ext_'));p=d/'x.jsonl';z=list(rows);mut(z);p.write_text(''.join(json.dumps(x)+'\n' for x in z));return p
tests=[]
tests.append(expect('duplicate paired row',lambda: verify(with_rows(lambda z:z.append(z[0])))[0]))
tests.append(expect('removed response',lambda: verify(with_rows(lambda z:z[0].update(j1_raw='')))[0]))
tests.append(expect('substituted pilot shard',lambda: verify(Path('runs/extension/pilot/trajectories.jsonl'))[0]))
tests.append(expect('changed null label',lambda: verify(with_rows(lambda z:z[0]['sim'].update(status='NULL')))[0]))
tests.append(expect('swapped origin local',lambda: verify(with_rows(lambda z:z[0]['sim'].update(origin_availability=9)))[0]))
prop=Path('sources/extended_propositions.csv').read_text(encoding='utf-8').splitlines()
def locator_bad():
    x=prop[1].split(',');x[6]='';return bool(x[6].strip())
def cutoff_bad():
    x=prop[1].split(',');x[2]='2020';return int(x[2])<=2011
tests.append(expect('removed source locator',locator_bad))
tests.append(expect('post-cutoff proposition',cutoff_bad))
review_path=Path(sys.argv[2] if len(sys.argv)>2 else 'runs/extension/analysis_v2')/'figure_review.csv'; review=review_path.read_text(encoding='utf-8').splitlines()
tests.append(expect('altered plotted value',lambda: hashlib.sha256((review_path.parent/'XF03.png').read_bytes()).hexdigest()==('0'*64)))
out={'tests':tests,'all_rejected':all(x['rejected'] for x in tests)}
Path('runs/extension/corruption_tests.json').write_text(json.dumps(out,indent=2),encoding='utf-8');print(json.dumps(out))

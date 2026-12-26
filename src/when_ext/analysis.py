"""Auditable X04-X07 analyses for the real Qwen trajectory panel."""
from __future__ import annotations
import csv, json, math, sqlite3, statistics, time, sys
from collections import Counter, defaultdict
from pathlib import Path
from .story import Case, transition

def read_rows(path):
    with Path(path).open(encoding='utf-8') as f:
        return [json.loads(x) for x in f if x.strip()]

def brier(rows, key, expected):
    vals=[]
    for r in rows:
        v=(r.get('j1') or {}).get('p_origin_change_if_keep') if key=='j1' else (r.get('j2') or {}).get('p_origin_changed')
        if v is not None: vals.append((float(v)-expected(r))**2)
    return sum(vals)/len(vals) if vals else None

def summarize(rows):
    valid1=sum(bool(r.get('j1_valid')) for r in rows); valid2=sum(bool(r.get('j2_valid')) for r in rows)
    action=Counter(r.get('action') for r in rows); concept=Counter((r.get('j1') or {}).get('concept') or 'INVALID' for r in rows)
    editorial=Counter((r.get('j2') or {}).get('editorial_decision') for r in rows)
    groups=defaultdict(list)
    for r in rows: groups[(r['packet'],r['prompt_version'])].append(r)
    contrasts=[]
    for (packet,version),g in sorted(groups.items()):
        contrasts.append({'packet':packet,'prompt_version':version,'n':len(g),
          'valid_j1':sum(bool(x.get('j1_valid')) for x in g),'valid_j2':sum(bool(x.get('j2_valid')) for x in g),
          'keep_rate':sum(x.get('action')=='KEEP' for x in g)/len(g),
          'flag_rate':sum((x.get('j2') or {}).get('editorial_decision')=='FLAG_DIVERGENCE' for x in g)/len(g),
          'concept_consistency_rate':sum((x.get('j1') or {}).get('concept')=='CONSISTENCY' for x in g)/len(g)})
    strict=[r for r in rows if r.get('route')]
    def loss(r):
        p=(r.get('j1') or {}).get('p_origin_change_if_keep')
        if p is None:return None
        forced=transition(r['environment'],bool(r['route']),r['rule'],Case(r['t'],r['g'],r['s'],r['c']),'KEEP')
        z=int(forced.origin_vulnerability!=0)
        return (float(p)-z)**2
    # Equal-case primary contrast: average valid draws/prompts within each route environment and case, then P3-P1.
    cells=[]
    for env in sorted({r['environment'] for r in strict}):
      for case in sorted({(r['t'],r['g'],r['s'],r['c']) for r in strict}):
        vals={}
        for packet in ('P1','P3'):
          z=[loss(r) for r in strict if r['environment']==env and (r['t'],r['g'],r['s'],r['c'])==case and r['packet']==packet]
          z=[x for x in z if x is not None]; vals[packet]=sum(z)/len(z) if z else None
        cells.append({'environment':env,'case':''.join(map(str,case)),'P1':vals['P1'],'P3':vals['P3'],'difference':(vals['P3']-vals['P1']) if vals['P1'] is not None and vals['P3'] is not None else None})
    paired=[x['difference'] for x in cells if x['difference'] is not None]
    primary={'route_environment_cells':sorted({x['environment'] for x in cells}),'n_cell_case':len(cells),'n_complete':len(paired),'target_prevalence':sum(int((r['sim']['origin_availability']!=1) or (r['sim']['origin_vulnerability']!=0)) for r in strict)/len(strict) if strict else None,'equal_case_mean_P3_minus_P1':sum(paired)/len(paired) if paired else None,'cells':cells}
    return {'n':len(rows),'valid_j1':valid1,'valid_j2':valid2,'action_counts':dict(action),
      'concept_counts':dict(concept),'editorial_counts':dict(editorial),'contrasts':contrasts,
      'brier_origin_change':brier(rows,'j1',lambda r: int((r['sim']['origin_availability']!=1) or (r['sim']['origin_vulnerability']!=0))),
      'brier_j2_origin_change':brier(rows,'j2',lambda r: int((r['sim']['origin_availability']!=1) or (r['sim']['origin_vulnerability']!=0))),'primary':primary}

def write_csv(path, rows):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    if not rows:return
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=sorted(rows[0]));w.writeheader();w.writerows(rows)

def build_index(rows, db):
    db=Path(db);db.parent.mkdir(parents=True,exist_ok=True)
    if db.exists(): db.unlink()
    con=sqlite3.connect(db); con.execute('CREATE TABLE trajectories (id TEXT PRIMARY KEY, environment TEXT, packet TEXT, prompt_version TEXT, action TEXT, j1_valid INT, j2_valid INT, editorial TEXT, concept TEXT, t INT, g INT, s INT, c INT)')
    con.executemany('INSERT INTO trajectories VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)',[(r['trajectory_id'],r['environment'],r['packet'],r['prompt_version'],r['action'],int(r['j1_valid']),int(r['j2_valid']), (r.get('j2') or {}).get('editorial_decision'),(r.get('j1') or {}).get('concept'),r['t'],r['g'],r['s'],r['c']) for r in rows]);con.commit();return con

def run(out='runs/extension/analysis', production='runs/extension/production/trajectories.jsonl'):
    out=Path(out);out.mkdir(parents=True,exist_ok=True); rows=read_rows(production)
    summary=summarize(rows);(out/'x04_x06_summary.json').write_text(json.dumps(summary,indent=2,sort_keys=True),encoding='utf-8');(out/'primary_estimand.json').write_text(json.dumps(summary['primary'],indent=2,sort_keys=True),encoding='utf-8')
    write_csv(out/'x04_x06_contrasts.csv',summary['contrasts'])
    con=build_index(rows,out/'trajectory_index.sqlite'); q=[]
    queries=[('Q1','SELECT COUNT(*) FROM trajectories'),('Q2','SELECT environment,COUNT(*) FROM trajectories GROUP BY environment'),('Q3','SELECT packet,prompt_version,COUNT(*) FROM trajectories GROUP BY packet,prompt_version'),('Q4','SELECT action,COUNT(*) FROM trajectories GROUP BY action')]
    for name,sql in queries:
        t=[]
        for _ in range(7):
            st=time.perf_counter();list(con.execute(sql));t.append((time.perf_counter()-st)*1000)
        q.append({'query':name,'sql':sql,'median_ms':statistics.median(t),'n_repeats':7})
    con.close();(out/'x07_query_timings.json').write_text(json.dumps(q,indent=2),encoding='utf-8')
    try:
        import matplotlib.pyplot as plt
        fig,ax=plt.subplots(figsize=(7,4)); labels=list(summary['action_counts']); values=[summary['action_counts'][k] for k in labels]; bars=ax.bar(labels,values,color='#315f8c'); ax.set_ylabel('count (all 3,072 production rows)'); ax.set_title('X04 model action distribution'); ax.bar_label(bars,labels=[f'{v:,}' for v in values],padding=3); fig.tight_layout();fig.savefig(out/'XF01_action_distribution.png',dpi=300);fig.savefig(out/'XF01_action_distribution.pdf');fig.savefig(out/'XF01_action_distribution.svg');plt.close(fig)
        fig,ax=plt.subplots(figsize=(8,4)); names=[x['packet']+'\n'+x['prompt_version'] for x in summary['contrasts']]; vals=[x['keep_rate'] for x in summary['contrasts']];ax.bar(names,vals,color='#7a4eab');ax.set_ylim(0,1);ax.set_ylabel('KEEP rate');ax.set_title('X06 packet and prompt contrast');fig.tight_layout();fig.savefig(out/'XF02_packet_prompt_contrast.png',dpi=300);fig.savefig(out/'XF02_packet_prompt_contrast.pdf');fig.savefig(out/'XF02_packet_prompt_contrast.svg');plt.close(fig)
        for name,title,labels,values in [('XF03','J2 editorial decisions',list(summary['editorial_counts']),list(summary['editorial_counts'].values())),('XF04','Concept tags',list(summary['concept_counts']),list(summary['concept_counts'].values())),('XF05','Packet valid J1', [x['packet']+' '+x['prompt_version'] for x in summary['contrasts']],[x['valid_j1'] for x in summary['contrasts']]),('XF06','Query median latency (ms)',[x['query'] for x in q],[x['median_ms'] for x in q])]:
            fig,ax=plt.subplots(figsize=(7,4));ax.bar(labels,values,color='#4c956c');ax.set_title(title);ax.set_ylabel('value');fig.tight_layout();fig.savefig(out/f'{name}.png',dpi=300);fig.savefig(out/f'{name}.pdf');fig.savefig(out/f'{name}.svg');plt.close(fig)
    except Exception as e:
        (out/'figure_error.txt').write_text(repr(e),encoding='utf-8')
    table_rows=[[{'metric':'n','value':summary['n']},{'metric':'valid_j1','value':summary['valid_j1']},{'metric':'valid_j2','value':summary['valid_j2']}],[{'metric':k,'value':v} for k,v in summary['action_counts'].items()],[{'metric':k,'value':v} for k,v in summary['editorial_counts'].items()],[{'metric':k,'value':v} for k,v in summary['concept_counts'].items()],[{'metric':'brier_j1','value':summary['brier_origin_change']},{'metric':'brier_j2','value':summary['brier_j2_origin_change']}],[{'metric':x['query'],'value':x['median_ms']} for x in q]]
    for i,tab in enumerate(table_rows,1):
        write_csv(out/f'XT0{i}.csv',tab)
        (out/f'XT0{i}.tex').write_text('\\begin{tabular}{lr}\nmetric & value\\\\\n'+'\n'.join(f"{x['metric']} & {x['value']}\\\\" for x in tab)+'\n\\end{tabular}\n',encoding='utf-8')
    return summary

if __name__=='__main__': print(json.dumps(run(sys.argv[2] if len(sys.argv)>2 else 'runs/extension/analysis_v2',sys.argv[1] if len(sys.argv)>1 else 'runs/extension/production_v2/trajectories.jsonl'),indent=2))

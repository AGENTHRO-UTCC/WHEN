from pathlib import Path
import json,sys

src=Path(sys.argv[1] if len(sys.argv)>1 else 'runs/extension/production/trajectories.jsonl')
out=Path(sys.argv[2] if len(sys.argv)>2 else 'runs/extension/observatory.html')
rows=[json.loads(x) for x in src.read_text(encoding='utf-8').splitlines() if x.strip()]
data=json.dumps(rows,separators=(',',':'))
page='''<!doctype html><meta charset="utf-8"><title>WHEN Extended Observatory</title><style>body{font:14px system-ui;margin:24px}select,button{margin:4px;padding:6px}pre{white-space:pre-wrap;background:#f4f4f4;padding:12px}</style><h1>WHEN extended offline observatory</h1><p>Real stored trajectories only; no inference is performed by this page.</p><select id="env"></select><select id="case"></select><select id="packet"></select><button onclick="show()">Explore</button><button onclick="download()">Export JSON</button><div id="out"></div><script>const rows=__DATA__;const uniq=a=>[...new Set(a)].sort();function fill(id,v){document.getElementById(id).innerHTML=v.map(x=>`<option>${x}</option>`).join('')}fill('env',uniq(rows.map(x=>x.environment)));fill('case',uniq(rows.map(x=>''+x.t+x.g+x.s+x.c)));fill('packet',uniq(rows.map(x=>x.packet)));function show(){let e=env.value,c=case.value,p=packet.value;let z=rows.filter(x=>x.environment==e&&''+x.t+x.g+x.s+x.c==c&&x.packet==p);out.innerHTML=z.map(x=>`<h2>${x.trajectory_id}</h2><pre>${JSON.stringify(x,null,2)}</pre>`).join('')||'<p>No row</p>'}function download(){let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(rows,null,2)],{type:'application/json'}));a.download='trajectory_export.json';a.click()}</script>'''.replace('__DATA__',data)
out.write_text(page,encoding='utf-8')

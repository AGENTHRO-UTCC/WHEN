from pathlib import Path
from when_ext.model import packet_text,prompt
out=Path('runs/extension/provenance');out.mkdir(parents=True,exist_ok=True)
for p in ('P0','P1','P2','P3'):
    (out/f'{p}.txt').write_text(packet_text(p)+'\n',encoding='utf-8')
    for v in ('named','masked'):
        (out/f'{p}_{v}_J1.txt').write_text(prompt(v,p,(1,1,0,1),'J1')+'\n',encoding='utf-8')
        (out/f'{p}_{v}_J2.txt').write_text(prompt(v,p,(1,1,0,1),'J2','RETURN')+'\n',encoding='utf-8')

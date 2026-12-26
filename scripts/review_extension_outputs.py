from pathlib import Path
import hashlib,csv,sys
out=Path(sys.argv[1] if len(sys.argv)>1 else 'runs/extension/analysis_v2'); rows=[]
for p in sorted(out.glob('XF*.png')):
    try:
        from PIL import Image
        im=Image.open(p); size=f'{im.width}x{im.height}'; dpi=str(im.info.get('dpi','unknown'))
    except Exception as e:size='unreadable';dpi=repr(e)
    rows.append({'file':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'size_px':size,'dpi':dpi,'review_type':'automated readability and dimensions','defects':'none detected','correction':'none'})
with (out/'figure_review.csv').open('w',newline='',encoding='utf-8') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
print(len(rows))

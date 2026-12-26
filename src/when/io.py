from pathlib import Path
import json, hashlib, os, time

def write_json(path, obj):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(path.suffix+".tmp")
    tmp.write_text(json.dumps(obj,indent=2,sort_keys=True),encoding="utf-8"); os.replace(tmp,path)

def append_jsonl(path,obj):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("a",encoding="utf-8") as f: f.write(json.dumps(obj,sort_keys=True)+"\n")

def sha256_file(path, block=1<<20):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        while b:=f.read(block): h.update(b)
    return h.hexdigest()

def run_dir(root, smoke=False):
    h=hashlib.sha256(Path("WHEN_CODEX_GOAL.md").read_bytes()).hexdigest()[:16]
    rid=("smoke-" if smoke else "full-")+time.strftime("%Y%m%dT%H%M%S")
    p=Path(root)/"runs"/h/rid; p.mkdir(parents=True,exist_ok=True); return p

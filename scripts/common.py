import csv, json,hashlib,os,sys,shutil,subprocess as sp,collections as co,tempfile,math,re,itertools,concurrent.futures as cf
from pathlib import Path
root=Path(__file__).resolve().parents[1]
os.chdir(root)
C=Path('work/pcb-corpus')
E=Path('evidence')
W=Path('work')
def read(p):return json.loads(Path(p).read_text())
def dump(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,indent=1,ensure_ascii=False)+'\n')
def table(p,rows):
    rows=list(rows)
    with open(p,'w') as f:
        w=csv.DictWriter(f,list(dict.fromkeys(k for a in rows for k in a)),lineterminator='\n')
        w.writeheader();w.writerows(rows)
def load(p):
    with open(p) as f:return list(csv.DictReader(f))
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):return sha(p.read_bytes()) if p.is_file() else ''
def folder(i):return C/'boards'/i
def size(n):return 'S' if n<40 else 'M' if n<150 else 'L' if n<400 else 'XL'
M={b['id']:b for b in read(C/'manifest.json')}
def split():return {b['id']:b for b in load(E/'split.csv')}
def dev():return sorted(i for i,b in split().items() if b['split']=='audit')
def report(i,mode='original'):return read(E/mode/(i+'.json'))

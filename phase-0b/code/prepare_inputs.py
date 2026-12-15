"""Optional clean-room fetch. Retrieve only files for the 14 pinned pilots.
Run scripts/debs.py first to provision work/kicad. With a positional argument,
use its existing work/pcb-corpus directory for just these inputs, offline.
"""
import sys, json, hashlib, csv, shutil, subprocess, urllib.request, urllib.parse
from pathlib import Path
root=Path(__file__).resolve().parents[2]
E=root/'evidence'
digest=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert digest(E/'freeze.json')=='d48bb091dfaaae2b80c3bad99904eaa25e23aac08571974d6058b62be876bf98'
lock=json.loads((E/'freeze.json').read_text())
for f,h in lock.items():
    if f.startswith('work/geometry/'):continue
    assert digest(root/f)==h,f
def get(name):
    with (E/name).open() as f:return list(csv.DictReader(f))
ids={r['id'] for r in get('tasks.csv')}
assert len(ids)==14 and ids<={r['id'] for r in get('split.csv') if r['split']=='audit'}
pin=(E/'commit').read_text().strip()
source=root/'work/pilot-inputs'
work=source/'work';corpus=work/'pcb-corpus'
corpus.mkdir(parents=True,exist_ok=True)
(work/'geometry').mkdir(exist_ok=True)
if not (work/'kicad').exists():(work/'kicad').symlink_to(root/'work/kicad',target_is_directory=True)
(source/'scripts').mkdir(exist_ok=True)
for f in ['native.py','common.py','k9']:
    shutil.copy2(root/'scripts'/f,source/'scripts'/f)
(corpus/'manifest.json').write_text('[]\n')
for r in get('provenance.csv'):
    if r['id'] not in ids:continue
    i=r['id']
    for ext in ['pcb','pro','dru']:
        if not r[ext]:continue
        rel=Path('boards')/i/('board.kicad_'+ext)
        p=corpus/rel;p.parent.mkdir(parents=True,exist_ok=True)
        if not p.exists():
            if len(sys.argv)>1:
                shutil.copyfile(Path(sys.argv[1])/'work/pcb-corpus'/rel,p)
            else:
                url='https://raw.githubusercontent.com/punkfab/pcb-corpus/'+pin+'/'+urllib.parse.quote(str(rel))
                with urllib.request.urlopen(url,timeout=120) as response:blob=response.read()
                assert hashlib.sha256(blob).hexdigest()==r[ext]
                p.write_bytes(blob)
        assert digest(p)==r[ext],rel
    p=work/'geometry'/(i+'.json')
    if not p.exists():
        code="""import sys,json
sys.path.insert(0,'scripts')
import native as n
i=sys.argv[1]
b=n.k.LoadBoard(str((n.folder(i)/'board.kicad_pcb').resolve()))
(n.W/'geometry'/(i+'.json')).write_text(json.dumps(n.export(b),separators=(',',':')))"""
        subprocess.run(['scripts/k9','py','-c',code,i],cwd=source,check=True)
    assert digest(p)==lock[str(p.relative_to(source))],i
    print(i,'OK',flush=True)

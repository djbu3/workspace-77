"""Stage just development pilots in a private working directory for the frozen judge."""
import csv, hashlib, json, shutil, sys
from pathlib import Path
repo=Path(__file__).resolve().parents[2]
lab=repo/'work/lab'
source=Path(sys.argv[1]).resolve() # prior Phase 0 working root
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_text())
def rows(f):
    with (repo/'evidence'/f).open() as fp: return list(csv.DictReader(fp))
def copy(src,dest):
    dest.parent.mkdir(exist_ok=True,parents=True)
    if dest.exists(): assert sha(src)==sha(dest),dest
    else: shutil.copy2(src,dest)
lock=repo/'evidence/freeze.json'
assert sha(lock)=='d48bb091dfaaae2b80c3bad99904eaa25e23aac08571974d6058b62be876bf98'
pilots=rows('tasks.csv')
ids={t['id'] for t in pilots}
assert len(pilots)==len(ids)==14 and ids<={t['id'] for t in rows('split.csv') if t['split']=='audit'}
assert ids=={t['id'] for t in rows('eligible.csv')}
for file in ('freeze.json','eligible.csv','matching_exclusions.csv','proposals.csv','confirmation.csv'):
    copy(repo/'evidence'/file, lab/'evidence'/file)
kicad=lab/'work/kicad'
kicad.parent.mkdir(exist_ok=True,parents=True)
if not kicad.exists(): kicad.symlink_to(source/'work/kicad',target_is_directory=True)
for path,digest in read(lock).items():
    if path.startswith('work/geometry/'): assert Path(path).stem in ids
    if not path.startswith('work/kicad/'):
        copy((source if path.startswith('work/') else repo)/path,lab/path)
    assert sha(lab/path)==digest,path
corpus=lab/'work/pcb-corpus'
corpus.mkdir(exist_ok=True)
# common.py imports M. Neither check() nor native refill uses its entries.
(corpus/'manifest.json').write_text('[]\n')
for i in sorted(ids):
    meta=next(t for t in rows('provenance.csv') if t['id']==i)
    for ext in ('pcb','pro','dru'):
        f=Path('work/pcb-corpus/boards')/i/('board.kicad_'+ext)
        if meta[ext]:
            copy(source/f,lab/f)
            assert sha(lab/f)==meta[ext]
        else: assert not (lab/f).exists() and not (source/f).exists()
    # Seed the cache only with the archived Phase 0 trials. Bind raw DRC reports
    # to the release, and the working graphs to their signed-off verdict hashes.
    if '--fresh' in sys.argv: continue
    for d in sorted((repo/'evidence/checks'/i).iterdir()):
        v=read(d/'verdict.json')
        assert v['frozen']==sha(lock) and v['id']==i and d.name==f"{v['x']}_{v['y']}"
        for fn in ('drc.json','verdict.json','fill.log','drc.log'):
            copy(d/fn,lab/d.relative_to(repo)/fn)
        graph=Path('work/check')/i/d.name/'board.graph.json'
        copy(source/graph,lab/graph)
        assert sha(lab/graph)==v['graph_sha']
print('Staged',len(ids),'development tasks at',lab)

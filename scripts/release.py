"""Build a local review package. Raw design files, papers and sealed reports stay local."""
from common import *
import zipfile
top=['RESEARCH_DECISION.md','DATASET_AUDIT.md','FAILURE_TAXONOMY.csv','FAILURE_GALLERY.html','LITERATURE_REVIEW.md','BASELINE_RESULTS.csv','VERIFIER_SPEC.md']
files=[Path(x) for x in top]
for p in (E,Path('scripts')):
    files.extend(f for f in sorted(p.rglob('*')) if f.is_file() and not f.is_symlink() and '__pycache__' not in f.parts and f.name not in ['cases.py','progress.py','complete_repeat.py','repeat_extra.py'] and not (p==E and 'replication' in f.parts and 'checks' not in f.parts))
assert len(set(files))==len(files)
for r in load('FAILURE_TAXONOMY.csv'):
    for k in ['original','detail','experiment']:
        if r[k]:assert Path(r[k]) in files
for r in load('BASELINE_RESULTS.csv'):assert Path(r['evidence']) in files
for md in [f for f in files if f.suffix=='.md']:
    for link in re.findall(r'\]\(([^)]+)\)',md.read_text()):
        if '://' not in link:
            a=Path(link.split('#')[0])
            assert a in files or (a.is_dir() and any(a in f.parents for f in files)),(md,link)
assert not any(f.suffix.startswith('.kicad') or 'sealed' in f.parts or f.suffix=='.pdf' for f in files)
out=Path('Geometric_Optimization_Phase0.zip')
with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=7) as z:
    for f in files:z.write(f)
    z.writestr('SHA256SUMS',''.join(f'{digest(f)}  {f}\n' for f in files))
with zipfile.ZipFile(out) as z:
    assert not z.testzip()
    for r in z.read('SHA256SUMS').decode().splitlines():
        s,n=r.split('  ',1);assert sha(z.read(n))==s
print(len(files),'verified files',digest(out),out)

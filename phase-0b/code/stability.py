"""Fixed-count DRC-only controls and independent refilled trials of one archived baseline."""
from env0b import *
import json,lzma
oldE,oldW=j.E,j.W
t=tasks[13];i=t['id'];assert i=='ziteh__moco__moco-sc1'
coords=[(0,0),(0,-18)]
def width(d):
    z=[v for v in d['violations'] if v['type']=='connection_width']
    return [' '.join(sorted(u['uuid'] for u in v['items'])) for v in z]
def cli(x,y,n):
    p=Path('check')/i/f'{x}_{y}'
    src=oldW/'counterchecks'/p
    dest=oldW/'byte_controls'/str(n)/p
    dest.mkdir(exist_ok=True,parents=True)
    board=dest/'board.kicad_pcb'
    report=dest/'drc.json'
    v=j.read(oldE/'counterchecks'/'checks'/i/p.name/'verdict.json')
    for ext in ('pro','dru','pcb'):
        file='board.kicad_'+ext
        if (src/file).exists():j.shutil.copyfile(src/file,dest/file)
        if ext!='pcb':assert j.digest(dest/file)==j.digest(j.folder(i)/file)
    assert j.digest(board)==v['refill_sha']
    if not report.exists():
        j.sp.run(['scripts/k9','pcb','drc','--format','json','--units','mm','--severity-all','--all-track-errors','-o',report,board],
                 env={**j.os.environ,'K9_HOME':str((dest/'cfg').resolve())},check=True,capture_output=True,timeout=600)
    assert j.digest(board)==v['refill_sha']
    return report,v
def fresh(x,y,n):
    sub=Path('fresh_controls')/str(n)
    j.E=oldE/sub;j.W=oldW/sub
    for d in [j.E,j.W]:d.mkdir(exist_ok=True,parents=True)
    for f in ['split.csv','freeze.json','provenance.csv']:j.shutil.copyfile(oldE/f,j.E/f)
    if not (j.E/'original').exists():(j.E/'original').symlink_to('../../original')
    if not (j.W/'geometry').exists():(j.W/'geometry').symlink_to('../../geometry')
    v=run_check(t,x,y)
    assert v and v['raw_sha']==j.read(oldE/'checks'/i/f'{x}_{y}'/'verdict.json')['raw_sha']
    return j.E/'checks'/i/f'{x}_{y}/drc.json',v
controls=[];files=[]
for mode,procedure in [('fixed_bytes',cli),('fresh_pair',fresh)]:
    for k in range(1,13):
        results=[procedure(x,y,k) for x,y in coords]
        a,b=[j.read(f) for f,v in results]
        va,vb=[v for f,v in results]
        assert j.hits(a,t) and not j.hits(b,t) and not vb['changed_contacts'] and vb['inventory_equal']
        ca,cb=j.counts(a),j.counts(b)
        delta=j.issue(b)-j.issue(a)
        ok=not ca[2] and not cb[2] and not delta and cb[0]<ca[0]
        if mode=='fresh_pair':assert ok==vb['accepted']
        single=dict(mode=mode,pair=k,reference_refill=va['refill_sha'],move_refill=vb['refill_sha'],reference_counts=str(ca),move_counts=str(cb),ref_width='|'.join(width(a)),move_width='|'.join(width(b)),new_types=' '.join(sorted(set(k[1] for k in delta))),passes=int(ok))
        print(mode,k,ok,single['new_types'],flush=True)
        controls.append(single)
        for (x,y),(f,v) in zip(coords,results):
            files.append((dict(mode=mode,pair=k,x=x,y=y,sha=j.digest(f),verdict=v if mode=='fresh_pair' else None),f))
j.table(out/'data/stability.csv',controls)
with lzma.open(out/'data/stability.xz','wb',preset=2) as arc:
    for meta,f in files:
        buf=f.read_bytes()
        arc.write((json.dumps(dict(**meta,nbytes=len(buf)),sort_keys=True)+'\n').encode()+buf)

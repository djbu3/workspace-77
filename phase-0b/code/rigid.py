"""Check that the collision witnesses use the same shapes after KiCad I/O.
On all pilot references and a nonzero checked move, compare dependency geometry
with source. The local archive separately checks inventory for every fully evaluated move.
"""
from native_grid import *
def ring(points):
    return [[round(1e6*x), round(1e6*y)] for x,y in points]
def subtract(parts,x,y):
    return [[[[a-25000*x,b-25000*y] for a,b in ring(line)] for line in poly] for poly in parts]
reports=[]
for t in n.load('evidence/tasks.csv'):
    i=t['id'];u=t['uid'];assert i in n.dev()
    fdir=n.W/'check'/i
    base=n.read(n.W/'geometry'/(i+'.json'))['objects']
    move=base[u]
    side=k.F_CrtYd if move['layer']=='F.Cu' else k.B_CrtYd
    # One representative move with an available refilled board, plus the
    # refilled reference itself. Pinned probes are built in the first batch.
    points=[(0,0)]
    for vf in sorted((n.E/'checks'/i).glob('*/verdict.json')):
        v=n.read(vf)
        if (v['x'] or v['y']) and v.get('counts') and (fdir/vf.parent.name/'board.kicad_pcb').exists():
            points.append((v['x'],v['y']));break
    assert len(points)==2
    for x,y in points:
        w=fdir/f'{x}_{y}'
        p=w/'board.kicad_pcb'
        if not p.exists():
            # The cache import omitted the normalized baseline design. A fresh
            # reconstruction below is only used to compare invariant geometry.
            p=n.W/'roundtrip'/i/'board.kicad_pcb'
            p.parent.mkdir(exist_ok=True,parents=True)
            for ext in ('pro','dru','pcb'):
                src=n.folder(i)/('board.kicad_'+ext)
                if src.exists():n.shutil.copyfile(src,p.parent/src.name)
            n.sp.run(['scripts/k9','py','scripts/native.py','refill',p],check=True,env={**n.os.environ,'K9_HOME':str((p.parent/'cfg').resolve())})
        else:assert n.digest(p)==n.read(n.E/'checks'/i/w.name/'verdict.json')['refill_sha']
        b=k.LoadBoard(str(p.resolve()))
        fp={n.uid(f):f for f in b.GetFootprints()}
        assert set(fp)=={id for id,r in base.items() if r['kind']=='fp'}
        for id,f in fp.items():
            f.BuildCourtyardCaches()
            c=n.poly(f.GetCourtyard(side))
            assert subtract(c,x if id==u else 0,y if id==u else 0)==subtract(base[id]['court'][move['layer'][0]],0,0),(i,id)
        f=fp[u]
        for pad in f.Pads():
            src=base[n.uid(pad)]
            assert subtract(n.shape(pad,f.GetLayer()),x,y)==subtract(src['polygon'],0,0),(i,n.uid(pad))
        reports.append(dict(id=i,x=x,y=y,footprints=len(fp),courts_equal=1,pad_geometry_equal=1,board_sha=n.digest(p)))
    print(i,'ok',flush=True)
n.table(result/'roundtrip.csv',reports)

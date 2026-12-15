"""Run under scripts/k9 py within work/lab. Native necessary conditions only.
No simulated DRC counts or affirmative verdicts. No candidate is deleted from the queue.
"""
from pathlib import Path
import csv,sys,json,itertools,collections,hashlib
sys.path.insert(0,str(Path('scripts').resolve()))
import native as n
import pcbnew as k
assert k.GetBuildVersion().startswith('9.0.8')
result=Path('../../phase-0b/data')
result.mkdir(exist_ok=True)
def coll(a,b):
    # Supply a location, selecting the same triangulation branch as the DRC provider.
    return a.BBoxFromCaches().Intersects(b.BBoxFromCaches()) and a.Collide(b,0,None,k.VECTOR2I())
def disjoint(a,b):
    return not (a.Collide(b,0,None,None) or b.Collide(a,0,None,None))
def cp(t):
    i=t['id'];u=t['uid'];h=t['neighbor']
    assert i in n.dev()
    raw=n.folder(i)/'board.kicad_pcb'
    orig=n.read(n.W/'geometry'/(i+'.json'))['objects']
    graph=n.read(n.W/'check'/i/'0_0/board.graph.json')
    drc=n.read(n.E/'checks'/i/'0_0/drc.json')
    assert n.digest(n.W/'check'/i/'0_0/board.graph.json')==n.read(n.E/'checks'/i/'0_0/verdict.json')['graph_sha']
    dru=n.folder(i)/'board.kicad_dru'
    assert not dru.exists() or 'courtyard' not in dru.read_text().lower()
    b=k.LoadBoard(str(raw.resolve()))
    fp={n.uid(f):f for f in b.GetFootprints()}
    f=fp[u]; side=f.GetLayer()
    layer=k.F_CrtYd if side==k.F_Cu else k.B_CrtYd
    for g in fp.values():g.BuildCourtyardCaches()
    assert fp[u].GetReference()==t['ref'] and fp[h].GetReference()==t['other']
    assert all(str(z['description'])=='Courtyards overlap' and z['severity']=='error' for z in drc['violations'] if z['type']=='courtyards_overlap')
    old=[tuple(sorted(a['uuid'] for a in v['items'])) for v in drc['violations'] if v['type']=='courtyards_overlap']
    assert len(old)<199 and tuple(sorted([u,h])) in old
    oldpairs={a if u==z else z for a,z in old if u in (a,z)}
    mover=f.GetCourtyard(layer)
    assert n.poly(mover)==orig[u]['court'][f.GetLayerName()[0]]
    others={id:g.GetCourtyard(layer) for id,g in fp.items() if id!=u and g.GetCourtyard(layer).OutlineCount()}
    # All same-face courts are included. Cache the provider's own broad-phase
    # query for speed. Still require the actual SHAPE_POLY_SET collision.
    def hits(z):
        return {id for id,v in others.items() if (coll(z,v) if u<id else coll(v,z))}
    assert hits(mover)==oldpairs,(i,hits(mover),oldpairs)
    # Only prove *loss* of an original pad contact. Check both visitation orders.
    # Only ordinary straight tracks on this copper layer or unconditional SMD
    # pads, with exactly one common copper layer, are admitted for this witness.
    pads={n.uid(p):p for g in fp.values() for p in g.Pads()}
    tracks={n.uid(p):p for p in b.GetTracks()}
    pairs=[]
    for a in f.Pads():
        p=n.uid(a)
        assert list(a.GetLayerSet().CuStack())==[side] and not a.ConditionallyFlashed(side)
        A=a.GetEffectiveShape(side,k.FLASHING_ALWAYS_FLASHED)
        for v in graph['contacts'][p]:
            if v in tracks:
                q=tracks[v]
                assert orig[v]['kind']=='PCB_TRACK' and q.GetLayer()==side
                B=q.GetEffectiveShape(side,k.FLASHING_NEVER_FLASHED)
            else:
                q=pads[v]
                assert orig[v]['smd'] and orig[v]['parent']!=u and not q.ConditionallyFlashed(side) and q.GetLayer()==side
                B=q.GetEffectiveShape(side,k.FLASHING_ALWAYS_FLASHED)
            assert not disjoint(A,B)
            pairs.append((p,v,A,B))
    rows=[]
    for x,y in itertools.product(range(-20,21),repeat=2):
        dv=k.VECTOR2I(25000*x,25000*y)
        z=k.SHAPE_POLY_SET(mover); z.Move(dv); z.BuildBBoxCaches()
        now=hits(z)
        lost=[]
        for p,v,A,B in pairs:
            s=A.Clone();s.Move(dv)
            if disjoint(s,B):lost.append(p+'/'+v)
        rows.append(dict(id=i,x=x,y=y,court_hit=int(h in now),additional_pairs=' '.join(sorted(now-oldpairs)),lost_edges=' '.join(sorted(lost))))
    assert not rows[840]['lost_edges'] and rows[840]['court_hit'] and not rows[840]['additional_pairs']
    print(i,len(old),len(pairs),collections.Counter((r['court_hit'],bool(r['additional_pairs']),bool(r['lost_edges'])) for r in rows),flush=True)
    return rows
if __name__=='__main__':
    rows=[]
    for t in n.load(n.E/'tasks.csv'):
        if len(sys.argv)<2 or any(s in t['id'] for s in sys.argv[1:]):
            rows.extend(cp(t))
    if len(sys.argv)==1:
        assert len(rows)==23534
        n.table(result/'native.csv',rows)

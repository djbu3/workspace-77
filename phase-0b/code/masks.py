"""Evaluate the native pair predicate alone on every eligible directed target.
This is descriptive and separate from judging the frozen 14 pilots.
"""
from native_grid import *
import gzip
rows=n.load('evidence/eligible.csv')
records=[]
for t in n.load('evidence/tasks.csv'):
    i=t['id']
    assert i in n.dev()
    b=k.LoadBoard(str((n.folder(i)/'board.kicad_pcb').resolve()))
    fp={n.uid(f):f for f in b.GetFootprints()}
    for g in fp.values():g.BuildCourtyardCaches()
    seen={}
    for r in rows:
        if r['id']!=i:continue
        u,v=r['uid'],r['neighbor']
        l=k.F_CrtYd if fp[u].GetLayer()==k.F_Cu else k.B_CrtYd
        a=fp[u].GetCourtyard(l);c=fp[v].GetCourtyard(l)
        def collision(x,y):
            z=k.SHAPE_POLY_SET(a)
            z.Move(k.VECTOR2I(25000*x,25000*y));z.BuildBBoxCaches()
            return coll(z,c) if u<v else coll(c,z)
        bits=''.join('1' if collision(x,y) else '0' for x,y in itertools.product(range(-20,21),repeat=2))
        assert bits[840]=='1'
        if (v,u) in seen:assert seen[(v,u)]==bits[::-1],(i,u,v)
        seen[(u,v)]=bits
        records.append(dict(key=r['key'],mask=bits))
    print(i,len(seen),flush=True)
assert len(records)==len(rows)
n.table(result/'masks.csv',records)

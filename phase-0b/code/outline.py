"""Batch the invariant prefix of judge.build. Confirm every failing point via check itself."""
from env0b import *
import itertools
data=out/'data'
data.mkdir(exist_ok=True)
rows=[]
for t in tasks:
    i=t['id']
    assert j.build(i,t,0,0)==(j.folder(i)/'board.kicad_pcb').read_bytes()
    g=j.read(j.W/'geometry'/(i+'.json')); ob=g['objects']; f=ob[t['uid']]
    shape=j.polygon(f['court'][f['layer'][0]])
    for p in f['pads']:shape=shape.union(j.polygon(ob[p]['polygon']))
    inset=j.polygon(g['outline']).buffer(-.01)
    failed=0
    for x,y in itertools.product(range(-20,21),repeat=2):
        # Zero is explicitly exempt (unchanged-board reference).
        inside=not (x or y) or inset.covers(j.translate(shape,x*.025,y*.025))
        if not inside:
            failed+=1
            v=j.check(t,x,y)
            assert v['reason']=='outside outline' and not v['accepted']
        rows.append(dict(id=i,x=x,y=y,inside=int(inside)))
    print(i,failed,flush=True)
j.table(data/'outline.csv',rows)

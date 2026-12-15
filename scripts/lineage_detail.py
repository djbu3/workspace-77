from common import *
import pcbnew as k
def inventory(i,a):
    b=k.LoadBoard(str((W/'history'/i/a/'board.kicad_pcb').resolve()))
    return co.Counter((f.GetReference(),p.GetNumber(),p.GetNetname()) for f in b.GetFootprints() for p in f.Pads())
rows=[]
for r in load(E/'history.csv'):
    if r['after_errors']==r['before_errors']:continue
    i=r['id'];a,b=[inventory(i,r[t]) for t in ('old','new')]
    for mode,diff in [('removed',a-b),('added',b-a)]:
        for (q,p,n),cnt in sorted(diff.items()):rows.append(dict(id=i,sha=r['new'],change=mode,component=q,pin=p,net=n,entries=cnt))
table(E/'changed_pins.csv',rows)

"""Topology and geometry screens on the scheduled revision pairs, never used as rewards."""
from common import *
import pcbnew as k
def xy(p):return (p.x,p.y)
def fingerprint(i,a):
    d=W/'history'/i/a; f=d/'board.kicad_pcb'
    b=k.LoadBoard(str(f.resolve()))
    parts=[];pads=[];place=[];tracks=[];edges=[]
    for q in b.GetFootprints():
        name=q.GetReference();parts.append((name,q.GetValue(),str(q.GetFPID().GetLibItemName())))
        place.append((name,xy(q.GetPosition()),q.GetOrientationDegrees(),q.GetLayerName(),q.IsLocked()))
        for p in q.Pads():pads.append((name,p.GetNumber(),p.GetNetname()))
    for q in b.GetTracks():
        t=(q.GetClass(),q.GetNetname(),q.GetLayerName(),xy(q.GetStart()),xy(q.GetEnd()),q.GetWidth(k.F_Cu) if isinstance(q,k.PCB_VIA) else q.GetWidth())
        tracks.append(t)
    for q in b.GetDrawings():
        if q.GetLayer()==k.Edge_Cuts:
            box=q.GetBoundingBox();edges.append((q.GetClass(),xy(box.GetOrigin()),xy(box.GetEnd())))
    return {n:co.Counter(v) for n,v in dict(parts=parts,pads=pads,place=place,tracks=tracks,edge_boxes=edges).items()}
out=[]
for r in load(E/'history.csv'):
    i=r['id'];a,b=[fingerprint(i,r[t]) for t in ('old','new')]
    row=dict(id=i,commit=r['new'])
    for k1 in a:
        row[k1+'_minus']=(a[k1]-b[k1]).total();row[k1+'_plus']=(b[k1]-a[k1]).total()
    out.append(row)
table(E/'revision_delta.csv',out)
